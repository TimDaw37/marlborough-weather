#!/usr/bin/env python3
"""
Build the RAF Lyneham reference series and the College-vs-Lyneham calibration.

  1. Downloads NOAA GHCN-Daily station UKE00102158 (RAF Lyneham, 145 m, about 13 miles NW of
     Marlborough) if data/reference/ghcn_lyneham_UKE00102158.csv is not already present.
     GHCN-Daily is NOAA public-domain data.
  2. Writes data/reference/lyneham_monthly_1960_2026.csv  (temperature needs >= 24 daily values
     in the month, rainfall >= 25).
  3. Compares the College's WANHM printed annual totals (1966-78) and monthly values (1976-78)
     with Lyneham and writes data/lyneham_calibration_results.json, including the 1979-83
     bridge estimates (Lyneham + the College-minus-Lyneham mean offset; rain x the ratio).
The bridge estimates are for information only; the published College series uses MIDAS for 1979-83.
"""
import csv, json, math, os, urllib.request
from statistics import mean, stdev

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
REF = os.path.join(DATA, "reference")
os.makedirs(REF, exist_ok=True)


def pearson(xs, ys):
    n = len(xs)
    if n < 3:
        return None, n
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return (num / (dx * dy) if dx and dy else 0.0), n


raw = os.path.join(REF, "ghcn_lyneham_UKE00102158.csv")
if not os.path.exists(raw):
    url = "https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/UKE00102158.csv"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        open(raw, "wb").write(resp.read())
    print("Downloaded", raw)

mo_t, mo_r = {}, {}      # (year, month) -> daily values; GHCN stores tenths of a degree / of a mm
with open(raw, encoding="utf-8") as f:
    for r in csv.DictReader(f):
        d = r["DATE"]
        yr, m = int(d[:4]), int(d[5:7])
        tx, tn, pr = r.get("TMAX", "").strip(), r.get("TMIN", "").strip(), r.get("PRCP", "").strip()
        if tx and tn:
            mo_t.setdefault((yr, m), []).append((float(tx) / 10.0, float(tn) / 10.0))
        if pr:
            mo_r.setdefault((yr, m), []).append(float(pr) / 10.0)

lyn_mo = {}
for k in sorted(set(mo_t) | set(mo_r)):
    ts, rs = mo_t.get(k, []), mo_r.get(k, [])
    d = {"year": k[0], "month_num": k[1], "t_days": len(ts), "r_days": len(rs)}
    if len(ts) >= 24:
        d["avg_max_c"] = round(mean(x[0] for x in ts), 2)
        d["avg_min_c"] = round(mean(x[1] for x in ts), 2)
        d["mean_temp_c"] = round(0.5 * (d["avg_max_c"] + d["avg_min_c"]), 2)
    else:
        d["avg_max_c"] = d["avg_min_c"] = d["mean_temp_c"] = None
    d["rainfall_mm"] = round(sum(rs), 1) if len(rs) >= 25 else None
    lyn_mo[k] = d

fields = ["year", "month_num", "t_days", "avg_max_c", "avg_min_c", "mean_temp_c", "r_days", "rainfall_mm"]
with open(os.path.join(REF, "lyneham_monthly_1960_2026.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    for k in sorted(lyn_mo):
        w.writerow({kk: ("" if lyn_mo[k][kk] is None else lyn_mo[k][kk]) for kk in fields})

lyn_ann = {}
for yr in range(1960, 2026):
    mts = [lyn_mo[(yr, m)]["mean_temp_c"] for m in range(1, 13) if (yr, m) in lyn_mo and lyn_mo[(yr, m)]["mean_temp_c"] is not None]
    mrs = [lyn_mo[(yr, m)]["rainfall_mm"] for m in range(1, 13) if (yr, m) in lyn_mo and lyn_mo[(yr, m)]["rainfall_mm"] is not None]
    lyn_ann[yr] = {"mean_temp_c": round(mean(mts), 2) if len(mts) == 12 else None,
                   "rainfall_mm": round(sum(mrs), 1) if len(mrs) == 12 else None}

with open(os.path.join(DATA, "wanham_annual_totals_1966_1978.csv"), encoding="utf-8") as f:
    wanham_ann = list(csv.DictReader(f))
with open(os.path.join(DATA, "wanham_monthly_numeric_1976_1978.csv"), encoding="utf-8") as f:
    wanham_mn = list(csv.DictReader(f))

mc_t, ly_t, mc_r, ly_r = [], [], [], []
for r in wanham_ann:
    yr = int(r["year"])
    if lyn_ann[yr]["mean_temp_c"] is not None:
        mc_t.append(float(r["temp_c_std"])); ly_t.append(lyn_ann[yr]["mean_temp_c"])
    if lyn_ann[yr]["rainfall_mm"] is not None:
        mc_r.append(float(r["rain_mm_std"])); ly_r.append(lyn_ann[yr]["rainfall_mm"])
r_mct, n_mct = pearson(mc_t, ly_t)
off_mct = [a - b for a, b in zip(mc_t, ly_t)]
r_mcr, n_mcr = pearson(mc_r, ly_r)
rat_mcr = mean(mc_r) / mean(ly_r)

mct_m, lyt_m, mcr_m, lyr_m = [], [], [], []
for r in wanham_mn:
    if r["period"] == "Whole Year":
        continue
    k = (int(r["year"]), int(r["month_num"]))
    if k in lyn_mo and lyn_mo[k]["mean_temp_c"] is not None:
        mct_m.append(float(r["mean_c"])); lyt_m.append(lyn_mo[k]["mean_temp_c"])
    if k in lyn_mo and lyn_mo[k]["rainfall_mm"] is not None:
        mcr_m.append(float(r["rainfall_mm"])); lyr_m.append(lyn_mo[k]["rainfall_mm"])
rm_t, _ = pearson(mct_m, lyt_m)
rm_r, _ = pearson(mcr_m, lyr_m)

print("College 1966-78 vs Lyneham: temp n=%d r=%.4f offset=%+.3f C; rain n=%d r=%.4f ratio=%.3f"
      % (n_mct, r_mct, mean(off_mct), n_mcr, r_mcr, rat_mcr))
bridge = []
for yr in range(1979, 1984):
    lt, lr = lyn_ann[yr]["mean_temp_c"], lyn_ann[yr]["rainfall_mm"]
    bridge.append({"year": yr, "lyneham_temp_c": lt,
                   "est_marlborough_temp_c": round(lt + mean(off_mct), 2) if lt is not None else None,
                   "lyneham_rain_mm": lr,
                   "est_marlborough_rain_mm": round(lr * rat_mcr, 1) if lr is not None else None})
out = {
    "station": "RAF Lyneham (NOAA GHCN-Daily UKE00102158, 145 m ASL, 13 miles NW of Marlborough)",
    "college_1966_1978_vs_lyneham": {
        "n_t": n_mct, "temp_r": round(r_mct, 4), "temp_offset_c": round(mean(off_mct), 3),
        "temp_offset_sd": round(stdev(off_mct), 3), "n_r": n_mcr, "rain_r": round(r_mcr, 4),
        "rain_ratio": round(rat_mcr, 3), "monthly_1976_78_temp_r": round(rm_t, 4),
        "monthly_1976_78_rain_r": round(rm_r, 4),
    },
    "bridge_1979_1983": bridge,
}
with open(os.path.join(DATA, "lyneham_calibration_results.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)
print("Saved lyneham_monthly_1960_2026.csv and lyneham_calibration_results.json")
