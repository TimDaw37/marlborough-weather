#!/usr/bin/env python3
"""Polite HadUK-Grid v1.3.2 1 km monthly tasmax/tasmin point extraction at Marlborough College, 1884-1960
(the repository already holds 1961-2025). Same cell, source and one-request-at-a-time rules as
download_haduk_grid_point_polite.py: THREDDS NCSS at 51.416 N, 1.735 W, 3 s pause, back-off on 429/5xx,
resumable. The service answers anonymously (OGL v3 data); a CEDA token is only sent if you pass --token and
it is never printed (in testing, a Bearer header made the service return HTTP 500).

Usage:
    python scripts/download_haduk_maxmin_early.py 1884 1960 [--token]
    python scripts/build_maxmin_series.py
"""
import csv, io, os, sys, time
from pathlib import Path
import requests

LAT, LON = 51.416, -1.735   # MIDAS 00891 metadata, as in download_haduk_grid_point_polite.py
BASE = ("https://dap.ceda.ac.uk/thredds/ncss/badc/ukmo-hadobs/data/insitu/MOHC/HadOBS/HadUK-Grid/v1.3.2.ceda/1km/{v}/mon/v20260512/"
        "{v}_hadukgrid_uk_1km_mon_{y}01-{y}12.nc")
OUT = Path(__file__).resolve().parent.parent / "data" / "private" / "haduk_raw_maxmin"   # gitignored scratch
OUT.mkdir(parents=True, exist_ok=True)
args = [a for a in sys.argv[1:] if not a.startswith("--")]
Y1, Y2 = (int(args[0]), int(args[1])) if len(args) >= 2 else (1884, 1960)
s = requests.Session()
s.headers["User-Agent"] = "wiltshire-weather-research/1.0 (polite, one request at a time)"
if "--token" in sys.argv:
    tok = os.environ.get("CEDA_TOKEN", "").strip() or os.environ.get("CEDA_API_TOKEN", "").strip()
    if tok:
        s.headers["Authorization"] = f"Bearer {tok}"

n = 0
for y in range(Y1, Y2 + 1):
    for v in ("tasmax", "tasmin"):
        f = OUT / f"{v}_{y}.csv"
        if f.exists() and sum(1 for _ in f.open()) == 13:
            continue
        url = BASE.format(v=v, y=y) + f"?var={v}&latitude={LAT}&longitude={LON}&temporal=all&accept=csv"
        for attempt in range(8):
            try:
                r = s.get(url, timeout=180)
            except requests.RequestException as e:
                w = min(300, 10 * 2 ** attempt); print(f"  {type(e).__name__}; wait {w}s", flush=True); time.sleep(w); continue
            if r.status_code in (401, 403):
                sys.exit(f"STOP: HTTP {r.status_code} (access refused)")
            if r.status_code == 429 or r.status_code >= 500:
                ra = r.headers.get("Retry-After")
                w = int(ra) if ra and ra.isdigit() else min(300, 10 * 2 ** attempt)
                print(f"  HTTP {r.status_code}; wait {w}s", flush=True); time.sleep(w); continue
            r.raise_for_status(); break
        else:
            sys.exit("STOP: too many retries")
        rows = list(csv.reader(io.StringIO(r.text)))
        if len(rows) != 13:
            print(f"  WARNING {v} {y}: {len(rows)-1} rows", flush=True)
        tmp = f.with_suffix(".part"); tmp.write_text(r.text); tmp.replace(f); n += 1
        print(f"ok {v} {y}", flush=True); time.sleep(3)
print(f"done; {n} new files", flush=True)
