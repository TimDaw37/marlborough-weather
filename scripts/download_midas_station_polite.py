#!/usr/bin/env python3
"""
Polite downloader for one or more CEDA Met Office MIDAS Open stations.

Companion to download_midas_marlborough_polite.py (left unchanged). Same
pacing so we do not overload CEDA:

  - one request at a time (no threads, no parallel fetches)
  - at least 3 seconds between requests
  - exponential backoff on HTTP 429/5xx and on timeouts, honouring Retry-After
  - capped retries
  - skip complete already-downloaded files so a run can resume
  - requests.Session with a descriptive User-Agent
  - stream file downloads to disk
  - directory listings are fetched once per dataset and only in-range year
    files are requested
  - stop immediately on HTTP 401/403 (token rejected); do not retry or hammer

Token: read CEDA_TOKEN first, then fall back to CEDA_API_TOKEN.
The token value is never printed, echoed, or logged.

Usage:
  python download_midas_station_polite.py 00888_larkhill
  python download_midas_station_polite.py 00888_larkhill 00892_porton --start 1875 --end 1996

Output is written under data/midas_<id>_<name>/ next to this script's project
folder, matching the Marlborough layout.
"""
from __future__ import annotations

import argparse
import csv
import logging
import os
import re
import sys
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Optional
from urllib.parse import urlparse

import requests
from requests.exceptions import ConnectionError, RequestException, Timeout

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJ_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(PROJ_DIR, "data")
META_DIR = os.path.join(DATA_DIR, "reference_midas_meta")

DV = "dataset-version-202607"
DEFAULT_START = 1875
DEFAULT_END = 1996

REQUEST_DELAY_SEC = 3.0
MAX_RETRIES = 6
CONNECT_TIMEOUT = 20
READ_TIMEOUT = 90
MIN_COMPLETE_BYTES = 200
USER_AGENT = (
    "WiltshireWeatherResearch/1.1 "
    "(polite sequential MIDAS Open client; 1 request at a time, 3s pacing; "
    "Tim Daw, Wiltshire weather research)"
)
RETRY_HTTP = {429, 500, 502, 503, 504}
AUTH_HTTP = {401, 403}

DATASETS = {
    "temp": "uk-daily-temperature-obs",
    "rain": "uk-daily-rain-obs",
}

log = logging.getLogger("midas_station_polite")


class AuthRejected(Exception):
    def __init__(self, status: int, url: str):
        self.status = status
        self.url = url
        super().__init__(
            f"CEDA rejected the token with HTTP {status} for {safe_url(url)}. "
            "Stopping without further requests."
        )


def token_from_env() -> str:
    return (
        os.environ.get("CEDA_TOKEN", "").strip()
        or os.environ.get("CEDA_API_TOKEN", "").strip()
    )


def token_source_name() -> str:
    if os.environ.get("CEDA_TOKEN", "").strip():
        return "CEDA_TOKEN"
    if os.environ.get("CEDA_API_TOKEN", "").strip():
        return "CEDA_API_TOKEN"
    return "none"


def safe_url(url: str) -> str:
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path}"


def make_session(token: str) -> requests.Session:
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept": "*/*"})
    if token:
        session.headers["Authorization"] = f"Bearer {token}"
    return session


def retry_wait_seconds(response: Optional[requests.Response], attempt: int) -> int:
    fallback = min(120, 5 * (2 ** attempt))
    if response is None:
        return fallback
    raw = response.headers.get("Retry-After")
    if not raw:
        return fallback
    raw = raw.strip()
    if raw.isdigit():
        return max(int(raw), 5)
    try:
        dt = parsedate_to_datetime(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        wait = (dt - datetime.now(timezone.utc)).total_seconds()
        return max(5, min(int(wait) + 1, 300))
    except (TypeError, ValueError, OverflowError):
        return fallback


def polite_pause(seconds: float = REQUEST_DELAY_SEC) -> None:
    log.info("  pausing %.1fs before the next request", seconds)
    time.sleep(seconds)


def is_complete_file(path: str) -> bool:
    if not os.path.isfile(path):
        return False
    size = os.path.getsize(path)
    if size <= MIN_COMPLETE_BYTES:
        return False
    try:
        with open(path, "rb") as fh:
            fh.seek(0, os.SEEK_END)
            end = fh.tell()
            fh.seek(max(0, end - 8192))
            tail = fh.read().decode("utf-8", errors="replace")
        return "end data" in tail.lower()
    except OSError:
        return False


def request_with_retry(session: requests.Session, url: str, *, stream: bool):
    last_error: Optional[BaseException] = None
    for attempt in range(MAX_RETRIES):
        try:
            response = session.get(
                url,
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
                stream=stream,
                allow_redirects=True,
            )
            if response.status_code in AUTH_HTTP:
                response.close()
                raise AuthRejected(response.status_code, url)
            if response.status_code in RETRY_HTTP:
                wait = retry_wait_seconds(response, attempt)
                log.warning(
                    "  HTTP %s on %s — waiting %ss before retry %s/%s",
                    response.status_code,
                    os.path.basename(urlparse(url).path) or safe_url(url),
                    wait,
                    attempt + 1,
                    MAX_RETRIES,
                )
                response.close()
                time.sleep(wait)
                last_error = RuntimeError(f"HTTP {response.status_code}")
                continue
            if response.status_code == 404:
                return response
            response.raise_for_status()
            return response
        except AuthRejected:
            raise
        except (Timeout, ConnectionError) as exc:
            wait = retry_wait_seconds(None, attempt)
            log.warning(
                "  %s on %s — waiting %ss before retry %s/%s",
                type(exc).__name__,
                os.path.basename(urlparse(url).path) or safe_url(url),
                wait,
                attempt + 1,
                MAX_RETRIES,
            )
            last_error = exc
            time.sleep(wait)
        except RequestException as exc:
            status = getattr(getattr(exc, "response", None), "status_code", None)
            if status in AUTH_HTTP:
                raise AuthRejected(status, url) from exc
            if status == 404:
                if getattr(exc, "response", None) is not None:
                    return exc.response
            if status in RETRY_HTTP:
                wait = retry_wait_seconds(getattr(exc, "response", None), attempt)
                log.warning(
                    "  HTTP %s on %s — waiting %ss before retry %s/%s",
                    status,
                    os.path.basename(urlparse(url).path) or safe_url(url),
                    wait,
                    attempt + 1,
                    MAX_RETRIES,
                )
                last_error = exc
                time.sleep(wait)
                continue
            raise
    raise RuntimeError(
        f"Failed after {MAX_RETRIES} retries on {safe_url(url)}: {last_error}"
    )


def fetch_text(session: requests.Session, url: str) -> tuple[int, str]:
    response = request_with_retry(session, url, stream=False)
    try:
        response.encoding = response.encoding or "utf-8"
        return response.status_code, response.text
    finally:
        response.close()


def download_file(session: requests.Session, url: str, dest: str) -> int:
    tmp = dest + ".part"
    try:
        response = request_with_retry(session, url, stream=True)
        if response.status_code == 404:
            response.close()
            raise FileNotFoundError(f"HTTP 404 for {safe_url(url)}")
        try:
            written = 0
            with open(tmp, "wb") as fh:
                for chunk in response.iter_content(chunk_size=64 * 1024):
                    if chunk:
                        fh.write(chunk)
                        written += len(chunk)
        finally:
            response.close()
        if written <= MIN_COMPLETE_BYTES:
            raise RuntimeError(
                f"Downloaded {written} bytes for {os.path.basename(dest)}, which looks truncated"
            )
        os.replace(tmp, dest)
        if not is_complete_file(dest):
            raise RuntimeError(
                f"{os.path.basename(dest)} is missing the BADC 'end data' marker "
                f"({os.path.getsize(dest)} bytes); will retry on a later run"
            )
        return written
    except AuthRejected:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
    except Exception:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass
        raise


def parse_badc_header_rows(path: str):
    lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    data_idx = None
    for i, ln in enumerate(lines):
        if ln.strip().lower() == "data":
            data_idx = i
            break
    if data_idx is None:
        return []
    header = [h.strip() for h in lines[data_idx + 1].split(",")]
    rows = []
    for ln in lines[data_idx + 2 :]:
        if ln.strip().lower() == "end data":
            break
        if not ln.strip():
            continue
        vals = next(csv.reader([ln]))
        if len(vals) >= len(header):
            rows.append(dict(zip(header, vals)))
    return rows


def load_station_index():
    """Map src_id and folder slugs to (county, src_id, file_name, dataset)."""
    index = {}
    for key, ds in DATASETS.items():
        path = os.path.join(META_DIR, "temp_station-metadata.csv" if key == "temp" else "rain_station-metadata.csv")
        if key == "temp":
            path = os.path.join(META_DIR, "temp_station-metadata.csv")
        else:
            path = os.path.join(META_DIR, "rain_station-metadata.csv")
        if not os.path.isfile(path):
            continue
        for row in parse_badc_header_rows(path):
            src = row.get("src_id", "").strip()
            slug = row.get("station_file_name", "").strip()
            county = row.get("historic_county", "").strip()
            folder = f"{src}_{slug}" if src and slug else ""
            rec = {
                "src_id": src,
                "slug": slug,
                "county": county,
                "name": row.get("station_name", "").strip(),
                "folder": folder,
                "first_year": row.get("first_year"),
                "last_year": row.get("last_year"),
                "latitude": row.get("station_latitude"),
                "longitude": row.get("station_longitude"),
                "elevation": row.get("station_elevation"),
                "dataset": ds,
            }
            for k in (src, src.lstrip("0") or "0", slug, folder, folder.lower(), (src or "") + "_" + (slug or "")):
                if k:
                    index.setdefault(k.lower(), rec)
    return index


def resolve_station(spec: str, county_arg: Optional[str], index: dict) -> dict:
    raw = spec.strip().strip("/")
    key = raw.lower()
    rec = index.get(key)
    if rec is None and "_" in raw:
        src, slug = raw.split("_", 1)
        rec = index.get(src.lower()) or index.get(slug.lower())
        if rec is None:
            rec = {
                "src_id": src if re.fullmatch(r"\d+", src) else "",
                "slug": slug,
                "county": county_arg or "",
                "name": slug.replace("-", " ").upper(),
                "folder": raw if re.fullmatch(r"\d+_.+", raw) else f"{src}_{slug}",
            }
    if rec is None:
        if re.fullmatch(r"\d+", raw):
            raise SystemExit(
                f"Station {raw} was not found in the local MIDAS station metadata. "
                "Pass the folder name (e.g. 00888_larkhill) and --county."
            )
        raise SystemExit(f"Could not resolve station '{spec}'. Try e.g. 00888_larkhill.")
    if county_arg:
        rec = dict(rec)
        rec["county"] = county_arg
    if not rec.get("county"):
        raise SystemExit(
            f"No historic county known for {spec}. Pass --county (e.g. wiltshire)."
        )
    if not rec.get("folder"):
        rec["folder"] = f"{rec['src_id']}_{rec['slug']}"
    return rec


def list_year_files(session: requests.Session, ds_name: str, county: str, folder: str, y0: int, y1: int):
    base = (
        f"https://dap.ceda.ac.uk/badc/ukmo-midas-open/data/{ds_name}/"
        f"{DV}/{county}/{folder}/qc-version-1/"
    )
    log.info("Listing %s for %s (%s-%s) at %s", ds_name, folder, y0, y1, safe_url(base))
    status, html = fetch_text(session, base)
    polite_pause()
    if status == 404:
        log.info("  no %s directory for %s (HTTP 404) — skipping this dataset", ds_name, folder)
        return base, []
    found = sorted(set(re.findall(r'href="(midas-open_[^"]+qcv-1_(\d{4})\.csv)"', html)))
    target = [(fn, int(yr)) for fn, yr in found if y0 <= int(yr) <= y1]
    skipped = len(found) - len(target)
    log.info(
        "  directory has %s year file(s); %s in %s-%s%s",
        len(found),
        len(target),
        y0,
        y1,
        f"; {skipped} outside the range left undownloaded" if skipped else "",
    )
    return base, target


def download_dataset(session: requests.Session, rec: dict, ds_name: str, y0: int, y1: int):
    out_root = os.path.join(DATA_DIR, f"midas_{rec['folder']}", ds_name)
    os.makedirs(out_root, exist_ok=True)
    base, target_files = list_year_files(session, ds_name, rec["county"], rec["folder"], y0, y1)
    total = len(target_files)
    cached = downloaded = 0
    failed = []
    if total == 0:
        return out_root, failed, cached, downloaded, total
    log.info(
        "  resuming politely: 1 request at a time, %.1fs between files, skip complete copies",
        REQUEST_DELAY_SEC,
    )
    for idx, (fn, yr) in enumerate(target_files, 1):
        out_p = os.path.join(out_root, fn)
        if is_complete_file(out_p):
            cached += 1
            log.info(
                "  [%3d/%d] %s %s %s already complete (%s bytes) — skip",
                idx, total, rec["folder"], ds_name, yr, f"{os.path.getsize(out_p):,}",
            )
            continue
        if os.path.exists(out_p):
            log.info(
                "  [%3d/%d] %s %s %s present but incomplete (%s bytes) — re-download",
                idx, total, rec["folder"], ds_name, yr, f"{os.path.getsize(out_p):,}",
            )
        try:
            nbytes = download_file(session, base + fn, out_p)
            downloaded += 1
            log.info(
                "  [%3d/%d] %s %s %s downloaded (%s bytes)",
                idx, total, rec["folder"], ds_name, yr, f"{nbytes:,}",
            )
        except AuthRejected:
            raise
        except Exception as exc:
            failed.append((rec["folder"], ds_name, yr, fn, str(exc)))
            log.error("  [%3d/%d] %s %s %s FAILED: %s", idx, total, rec["folder"], ds_name, yr, exc)
        polite_pause()
    log.info(
        "Done %s %s: %s listed, %s already complete, %s newly downloaded, %s failed",
        rec["folder"], ds_name, total, cached, downloaded, len(failed),
    )
    return out_root, failed, cached, downloaded, total


def parse_args(argv):
    p = argparse.ArgumentParser(description="Polite MIDAS Open station downloader")
    p.add_argument(
        "station",
        nargs="+",
        help="Station folder or id, e.g. 00888_larkhill or 00888 (may repeat)",
    )
    p.add_argument("--county", help="Historic county folder (default: look up in local metadata)")
    p.add_argument("--start", type=int, default=DEFAULT_START, help="First year (inclusive)")
    p.add_argument("--end", type=int, default=DEFAULT_END, help="Last year (inclusive)")
    p.add_argument(
        "--datasets",
        default="temp,rain",
        help="Comma-separated: temp, rain (default: both)",
    )
    return p.parse_args(argv)


def main(argv=None) -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    args = parse_args(argv)
    token = token_from_env()
    if not token:
        log.error(
            "ERROR: neither CEDA_TOKEN nor CEDA_API_TOKEN is set. "
            "Get a free token at https://services.ceda.ac.uk/ and set CEDA_TOKEN."
        )
        return 1

    wanted = []
    for item in args.datasets.split(","):
        item = item.strip().lower()
        if item not in DATASETS:
            log.error("Unknown dataset %s (use temp and/or rain)", item)
            return 1
        wanted.append(DATASETS[item])

    index = load_station_index()
    stations = [resolve_station(spec, args.county, index) for spec in args.station]
    log.info("Using token from %s (value not logged)", token_source_name())
    log.info(
        "Stations: %s; years %s-%s; datasets %s",
        ", ".join(s["folder"] for s in stations),
        args.start,
        args.end,
        ", ".join(wanted),
    )

    started = time.monotonic()
    session = make_session(token)
    all_failed = []
    totals = {"listed": 0, "cached": 0, "new": 0}
    try:
        for rec in stations:
            log.info(
                "==== %s (%s, %s) ====",
                rec["folder"],
                rec.get("name") or rec["slug"],
                rec["county"],
            )
            for ds in wanted:
                _, failed, cached, new, listed = download_dataset(
                    session, rec, ds, args.start, args.end
                )
                all_failed.extend(failed)
                totals["listed"] += listed
                totals["cached"] += cached
                totals["new"] += new
    except AuthRejected as exc:
        log.error("%s", exc)
        return 2
    finally:
        session.close()

    elapsed = time.monotonic() - started
    log.info(
        "Summary: listed %s year-files, already complete %s, newly downloaded %s, "
        "failures %s; elapsed %.1f minutes",
        totals["listed"],
        totals["cached"],
        totals["new"],
        len(all_failed),
        elapsed / 60.0,
    )
    if all_failed:
        for folder, ds, yr, fn, msg in all_failed:
            log.error("  gap: %s %s %s (%s): %s", folder, ds, yr, fn, msg)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
