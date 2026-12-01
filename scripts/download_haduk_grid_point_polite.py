#!/usr/bin/env python3
"""Polite HadUK-Grid v1.3.2 1 km monthly point extraction (THREDDS NCSS) at Marlborough College.
One request at a time, 3 s pause, backoff on 429/5xx (Retry-After honoured, max 6 retries),
stop on 401/403, skip complete files. Token from CEDA_TOKEN or CEDA_API_TOKEN; never logged.

Usage:
    python scripts/download_haduk_grid_point_polite.py 1961 2025
    python scripts/combine_haduk_point_csvs.py data/private/haduk_raw data/haduk_grid_marlborough_1km_monthly_1961_2025.csv
    python scripts/build_modern_extension_and_trends.py
"""
import os, sys, time, csv, io
from pathlib import Path
import requests

LAT, LON = 51.416, -1.735   # MIDAS 00891 metadata
BASE = "https://dap.ceda.ac.uk/thredds/ncss/badc/ukmo-hadobs/data/insitu/MOHC/HadOBS/HadUK-Grid/v1.3.2.ceda/1km/{v}/mon/v20260512/{v}_hadukgrid_uk_1km_mon_{y}01-{y}12.nc"
OUT = Path(__file__).resolve().parent.parent / "data" / "private" / "haduk_raw"   # gitignored scratch
OUT.mkdir(parents=True, exist_ok=True)
VARS = ["tasmax", "tasmin", "rainfall"]
Y1, Y2 = int(sys.argv[1]) if len(sys.argv) > 1 else 1961, int(sys.argv[2]) if len(sys.argv) > 2 else 2025

tok = os.environ.get("CEDA_TOKEN", "").strip() or os.environ.get("CEDA_API_TOKEN", "").strip()
s = requests.Session()
s.headers["User-Agent"] = "wiltshire-weather-research/1.0 (polite, one request at a time)"
if tok:
    s.headers["Authorization"] = f"Bearer {tok}"

def get(url):
    for attempt in range(7):
        try:
            r = s.get(url, params=None, timeout=120)
        except requests.RequestException as e:
            wait = min(300, 5 * 2 ** attempt); print(f"  network error {type(e).__name__}; wait {wait}s", flush=True); time.sleep(wait); continue
        if r.status_code in (401, 403):
            sys.exit(f"STOP: HTTP {r.status_code} (access refused) for {url.split('?')[0]}")
        if r.status_code == 429 or r.status_code >= 500:
            ra = r.headers.get("Retry-After")
            wait = int(ra) if ra and ra.isdigit() else min(300, 5 * 2 ** attempt)
            print(f"  HTTP {r.status_code}; wait {wait}s", flush=True); time.sleep(wait); continue
        r.raise_for_status()
        return r.text
    sys.exit("STOP: too many retries")

n = 0
for y in range(Y1, Y2 + 1):
    for v in VARS:
        f = OUT / f"{v}_{y}.csv"
        if f.exists() and sum(1 for _ in f.open()) == 13:
            continue
        url = BASE.format(v=v, y=y) + f"?var={v}&latitude={LAT}&longitude={LON}&temporal=all&accept=csv"
        txt = get(url)
        rows = list(csv.reader(io.StringIO(txt)))
        if len(rows) != 13:
            print(f"  WARNING {v} {y}: {len(rows)-1} rows", flush=True)
        tmp = f.with_suffix(".part"); tmp.write_text(txt); tmp.replace(f)
        n += 1
        print(f"ok {v} {y}", flush=True)
        time.sleep(3)
print(f"done; {n} new files", flush=True)
