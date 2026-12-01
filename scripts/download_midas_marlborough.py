r"""
Download Marlborough College (00891_marlborough) daily temperature and rainfall CSVs
from CEDA Met Office MIDAS Open (dataset-version-202607) across ALL available years (1875-1996),
with polite rate limiting & automatic HTTP 429 retry/backoff, resume support (skips already-downloaded
files), clean daily deduplication, and monthly & annual aggregation.

Usage (PowerShell):
  $env:CEDA_TOKEN = "<your_token>"
  python <repo-root>/scripts\download_midas_marlborough.py
"""
import os
import re
import csv
import time
import urllib.request
import urllib.error
from statistics import mean, stdev

PROJ_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJ_DIR, "data")
MIDAS_DIR = os.path.join(DATA_DIR, "midas_00891_marlborough")
os.makedirs(MIDAS_DIR, exist_ok=True)

TOKEN = os.environ.get("CEDA_TOKEN", "").strip()
DV = "dataset-version-202607"
STN = "00891_marlborough"

# Polite sequential pacing to avoid CEDA HTTP 429 rate limits
REQUEST_DELAY_SEC = 0.75
MAX_RETRIES = 6


def fetch_url(url, token=None):
    headers = {"User-Agent": "Mozilla/5.0 (compatible; WiltshireWeatherResearch/1.0)"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    for attempt in range(MAX_RETRIES):
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
                return r.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            if e.code in (429, 503, 502, 504):
                retry_after = e.headers.get("Retry-After")
                if retry_after and retry_after.isdigit():
                    wait_s = max(int(retry_after), 5)
                else:
                    wait_s = min(60, 5 * (2 ** attempt))
                print(f"    HTTP {e.code} on {os.path.basename(url)} — waiting {wait_s}s before retry {attempt+1}/{MAX_RETRIES}...")
                time.sleep(wait_s)
                continue
            raise
    raise RuntimeError(f"Failed after {MAX_RETRIES} retries on {url}")


def parse_badc_csv(text):
    """Parse BADC-CSV format (header ends at line 'data', rows end at 'end data')."""
    lines = text.splitlines()
    data_idx = None
    for i, ln in enumerate(lines):
        if ln.strip().lower() == "data":
            data_idx = i
            break
    if data_idx is None or data_idx + 1 >= len(lines):
        return []
    header = [h.strip() for h in lines[data_idx + 1].split(",")]
    rows = []
    for ln in lines[data_idx + 2:]:
        if ln.strip().lower() == "end data":
            break
        if not ln.strip():
            continue
        vals = [v.strip() for v in ln.split(",")]
        if len(vals) >= len(header):
            rows.append(dict(zip(header, vals)))
    return rows


def download_dataset(ds_name, y_start=1875, y_end=1996):
    out_sub = os.path.join(MIDAS_DIR, ds_name)
    os.makedirs(out_sub, exist_ok=True)
    base = f"https://dap.ceda.ac.uk/badc/ukmo-midas-open/data/{ds_name}/{DV}/wiltshire/{STN}/qc-version-1/"
    print(f"\nListing {ds_name} ({y_start}-{y_end})...")
    html = fetch_url(base)
    files = sorted(set(re.findall(r'href="(midas-open_[^"]+qcv-1_(\d{4})\.csv)"', html)))
    target_files = [(fn, int(yr)) for fn, yr in files if y_start <= int(yr) <= y_end]
    total = len(target_files)
    cached = 0
    downloaded = 0
    print(f"Found {total} yearly CSVs for {ds_name}. Resuming gently (1 request every {REQUEST_DELAY_SEC}s)...")

    for idx, (fn, yr) in enumerate(target_files, 1):
        out_p = os.path.join(out_sub, fn)
        if os.path.exists(out_p) and os.path.getsize(out_p) > 200:
            cached += 1
            continue
        txt = fetch_url(base + fn, token=TOKEN)
        with open(out_p, "w", encoding="utf-8") as f:
            f.write(txt)
        downloaded += 1
        print(f"  [{idx:3d}/{total}] {ds_name} {yr} OK ({len(txt):,} bytes)")
        time.sleep(REQUEST_DELAY_SEC)

    print(f"Done {ds_name}: {total} total ({cached} already cached, {downloaded} newly downloaded).")
    return out_sub


def main():
    if not TOKEN:
        print("ERROR: CEDA_TOKEN environment variable is not set.")
        print("Get a free token at https://services.ceda.ac.uk/ and run:")
        print('  $env:CEDA_TOKEN="<your_token>"')
        print(r'  python <repo-root>/scripts\download_midas_marlborough.py')
        raise SystemExit(1)

    temp_dir = download_dataset("uk-daily-temperature-obs", 1875, 1996)
    rain_dir = download_dataset("uk-daily-rain-obs", 1875, 1996)

    # Deduplicate daily temperature observations by date, preferring qc version_num=1 and 24h 09:00 GMT
    daily_temp = {}  # date_str -> (priority, max_c, min_c)
    for fn in sorted(os.listdir(temp_dir)):
        if not fn.endswith(".csv"):
            continue
        rows = parse_badc_csv(open(os.path.join(temp_dir, fn), encoding="utf-8").read())
        for r in rows:
            hc = r.get("ob_hour_count", "")
            if hc not in ("24", ""):
                continue
            dt = r.get("ob_end_time", "")
            if len(dt) < 10:
                continue
            day_key = dt[:10]
            tx = r.get("max_air_temp", "")
            tn = r.get("min_air_temp", "")
            if tx in ("", "NA") or tn in ("", "NA"):
                continue
            try:
                tx_f, tn_f = float(tx), float(tn)
            except ValueError:
                continue
            ver = 1 if r.get("version_num", "") == "1" else 0
            is_09 = 1 if "09:00" in dt else 0
            prio = (ver, is_09)
            if day_key not in daily_temp or prio >= daily_temp[day_key][0]:
                daily_temp[day_key] = (prio, tx_f, tn_f)

    mo_temp = {}
    for day_key, (_, tx_f, tn_f) in daily_temp.items():
        yr, m = int(day_key[:4]), int(day_key[5:7])
        mo_temp.setdefault((yr, m), []).append((tx_f, tn_f))

    # Deduplicate daily rainfall by date, preferring ob_day_cnt=1 and version_num=1
    daily_rain = {}  # date_str -> (priority, prcp_mm)
    for fn in sorted(os.listdir(rain_dir)):
        if not fn.endswith(".csv"):
            continue
        rows = parse_badc_csv(open(os.path.join(rain_dir, fn), encoding="utf-8").read())
        for r in rows:
            dc = r.get("ob_day_cnt", "")
            if dc not in ("1", ""):
                continue
            dt = r.get("ob_date", "")
            if len(dt) < 10:
                continue
            day_key = dt[:10]
            pr = r.get("prcp_amt", "")
            if pr in ("", "NA"):
                continue
            try:
                pr_f = float(pr)
            except ValueError:
                continue
            ver = 1 if r.get("version_num", "") == "1" else 0
            prio = (ver, 1 if dc == "1" else 0)
            if day_key not in daily_rain or prio >= daily_rain[day_key][0]:
                daily_rain[day_key] = (prio, pr_f)

    mo_rain = {}
    for day_key, (_, pr_f) in daily_rain.items():
        yr, m = int(day_key[:4]), int(day_key[5:7])
        mo_rain.setdefault((yr, m), []).append(pr_f)

    # Save full monthly MIDAS Marlborough CSV (1875-1996)
    keys = sorted(set(mo_temp.keys()) | set(mo_rain.keys()))
    mo_out = []
    for yr, m in keys:
        ts = mo_temp.get((yr, m), [])
        rs = mo_rain.get((yr, m), [])
        av_max = round(mean(x[0] for x in ts), 2) if len(ts) >= 20 else ""
        av_min = round(mean(x[1] for x in ts), 2) if len(ts) >= 20 else ""
        av_mean = round(0.5 * (av_max + av_min), 2) if av_max != "" else ""
        rain_tot = round(sum(rs), 1) if len(rs) >= 25 else ""
        mo_out.append({
            "year": yr, "month_num": m, "temp_days": len(ts),
            "avg_max_c": av_max, "avg_min_c": av_min, "mean_temp_c": av_mean,
            "rain_days_obs": len(rs), "rainfall_mm": rain_tot,
        })

    mo_full_path = os.path.join(DATA_DIR, "midas_marlborough_monthly_1875_1996.csv")
    with open(mo_full_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(mo_out[0].keys()))
        w.writeheader()
        w.writerows(mo_out)

    # Also save annual summary CSV (complete 12-month years)
    yrs_all = sorted(set(r["year"] for r in mo_out))
    ann_out = []
    for yr in yrs_all:
        sub = [r for r in mo_out if r["year"] == yr]
        t_mos = [r["mean_temp_c"] for r in sub if r["mean_temp_c"] != ""]
        tx_mos = [r["avg_max_c"] for r in sub if r["avg_max_c"] != ""]
        tn_mos = [r["avg_min_c"] for r in sub if r["avg_min_c"] != ""]
        r_mos = [r["rainfall_mm"] for r in sub if r["rainfall_mm"] != ""]
        ann_out.append({
            "year": yr,
            "temp_months": len(t_mos),
            "avg_max_c": round(mean(tx_mos), 2) if len(tx_mos) == 12 else "",
            "avg_min_c": round(mean(tn_mos), 2) if len(tn_mos) == 12 else "",
            "mean_temp_c": round(mean(t_mos), 2) if len(t_mos) == 12 else "",
            "rain_months": len(r_mos),
            "rain_mm": round(sum(r_mos), 1) if len(r_mos) == 12 else "",
        })
    ann_path = os.path.join(DATA_DIR, "midas_marlborough_annual_1875_1996.csv")
    with open(ann_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(ann_out[0].keys()))
        w.writeheader()
        w.writerows(ann_out)
