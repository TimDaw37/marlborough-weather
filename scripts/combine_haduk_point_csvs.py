#!/usr/bin/env python3
"""Combine per-year HadUK-Grid NCSS point CSVs into one tidy monthly file."""
import csv, sys
from pathlib import Path
raw = Path(sys.argv[1]); out = Path(sys.argv[2])
vals = {}
for f in sorted(raw.glob("*.csv")):
    var = f.stem.rsplit("_", 1)[0]
    rows = list(csv.reader(f.open()))[1:]
    for r in rows:
        y, m = int(r[0][:4]), int(r[0][5:7])
        vals.setdefault((y, m), {})[var] = round(float(r[3]), 3)
with out.open("w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["year", "month", "tasmax_c", "tasmin_c", "rainfall_mm"])
    for (y, m) in sorted(vals):
        d = vals[(y, m)]
        w.writerow([y, m, d.get("tasmax", ""), d.get("tasmin", ""), d.get("rainfall", "")])
print(f"wrote {out} with {len(vals)} months")
