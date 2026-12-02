#!/usr/bin/env python3
"""Mean annual maximum and minimum temperature for Marlborough, 1865-2025 (days and nights).

Inputs (all in data/; every source is open and already in the repository, except the early HadUK-Grid
months, which download_haduk_maxmin_early.py fetches into data/private/haduk_raw_maxmin first):
  midas_marlborough_monthly_1875_1996.csv / _annual_  Marlborough College, CEDA MIDAS Open 00891 (OGL v3)
  marlborough_college_1865_1883_annual.csv            Victorian College tables (mean daily max and min)
  mwr_marlborough_1884_1885_monthly.csv, mwr_marlborough_1905_1920_annual.csv   Met Office Monthly Weather Report
  haduk_grid_marlborough_1km_monthly_1961_2025.csv    HadUK-Grid v1.3.2 1 km cell at the College
  data/private/haduk_raw_maxmin/                      the same cell, 1884-1960 (raw downloads)
  reference/hadcet_maxtemp_monthly_totals.txt, hadcet_mintemp_monthly_totals.txt   Met Office HadCET (national check)

Outputs:
  data/haduk_grid_marlborough_1km_tasmax_tasmin_monthly_1884_2025.csv   monthly cell values, 1884-2025
  data/marlborough_maxmin_annual_1865_2025.csv                          annual series (see DATA_DICTIONARY.md)
  data/marlborough_maxmin_summary.json                                  offsets, 30-year means, trends
  charts/fig10_marlborough_max_min.png

Method (the same as the mean-temperature series, build_modern_extension_and_trends.py)
  * 1994 onward: College-equivalent = HadUK-Grid cell + (College minus HadUK), offsets from the 1961-1993
    overlap months, separately for Tmax and Tmin.
  * The 1984 site move: the College minus HadUK difference steps up after 1984. The columns *_pre1984_site
    remove that step (1984-1993 readings minus the step; 1994 onward HadUK plus the 1961-1983 offset), so
    they continue the old site. The columns without the suffix are as measured, like the mean series.
  * Trends: ordinary least squares, 95% interval widened for lag-1 persistence (Santer et al. 2008).
"""
import csv, glob, json, math, os
import numpy as np
from scipy import stats

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(BASE, "data"); C = os.path.join(BASE, "charts"); R = os.path.join(D, "reference")
RAW = os.path.join(D, "private", "haduk_raw_maxmin")
os.makedirs(C, exist_ok=True)
OV1, OV2 = 1961, 1993
LAST = 2025

def num(v):
    v = (v or "").strip()
    return None if v == "" else float(v)

# ------------------------------------------------------------------ HadUK-Grid monthly cell values 1884-2025
monthly_out = os.path.join(D, "haduk_grid_marlborough_1km_tasmax_tasmin_monthly_1884_2025.csv")
had = {}
for r in csv.DictReader(open(os.path.join(D, "haduk_grid_marlborough_1km_monthly_1961_2025.csv"), encoding="utf-8")):
    had[(int(r["year"]), int(r["month"]))] = (num(r["tasmax_c"]), num(r["tasmin_c"]))
raw_files = glob.glob(os.path.join(RAW, "tasmax_*.csv"))
if raw_files:
    for y in range(1884, 1961):
        cols = {}
        for v in ("tasmax", "tasmin"):
            fp = os.path.join(RAW, f"{v}_{y}.csv")
            rows = list(csv.reader(open(fp, encoding="utf-8")))[1:]
            assert len(rows) == 12, f"{fp}: {len(rows)} rows"
            cols[v] = [float(r[3]) for r in rows]
            assert all(r[0].startswith(f"{y}-{i+1:02d}") for i, r in enumerate(rows)), f"{fp}: months out of order"
        for m in range(12):
            had[(y, m + 1)] = (round(cols["tasmax"][m], 3), round(cols["tasmin"][m], 3))   # as written to the CSV, so a rebuild from it is identical
    with open(monthly_out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["year", "month", "tasmax_c", "tasmin_c"])
        for (y, m) in sorted(had):
            tx, tn = had[(y, m)]
            w.writerow([y, m, f"{tx:.3f}", f"{tn:.3f}"])
else:
    for r in csv.DictReader(open(monthly_out, encoding="utf-8")):
        had[(int(r["year"]), int(r["month"]))] = (num(r["tasmax_c"]), num(r["tasmin_c"]))

def had_year(y, k):
    v = [had.get((y, m), (None, None))[k] for m in range(1, 13)]
    return float(np.mean(v)) if all(x is not None for x in v) else None

# ------------------------------------------------------------------ College observations
midas_m = {}
for r in csv.DictReader(open(os.path.join(D, "midas_marlborough_monthly_1875_1996.csv"), encoding="utf-8")):
    midas_m[(int(r["year"]), int(r["month_num"]))] = (num(r["avg_max_c"]), num(r["avg_min_c"]))
midas_a = {}
for r in csv.DictReader(open(os.path.join(D, "midas_marlborough_annual_1875_1996.csv"), encoding="utf-8")):
    if r["avg_max_c"] and r["avg_min_c"] and int(r["temp_months"]) == 12:
        midas_a[int(r["year"])] = (float(r["avg_max_c"]), float(r["avg_min_c"]))
vic = {int(r["year"]): (num(r["tmax_mean_c"]), num(r["tmin_mean_c"]))
       for r in csv.DictReader(open(os.path.join(D, "marlborough_college_1865_1883_annual.csv"), encoding="utf-8"))}
mwr85 = {}
for r in csv.DictReader(open(os.path.join(D, "mwr_marlborough_1884_1885_monthly.csv"), encoding="utf-8")):
    mwr85.setdefault(int(r["year"]), []).append((float(r["tmax_c"]), float(r["tmin_c"])))
mwr85 = {y: (float(np.mean([a for a, b in v])), float(np.mean([b for a, b in v]))) for y, v in mwr85.items() if len(v) == 12}
mwr05 = {int(r["year"]): (num(r["tmax_c"]), num(r["tmin_c"]))
         for r in csv.DictReader(open(os.path.join(D, "mwr_marlborough_1905_1920_annual.csv"), encoding="utf-8"))}

def hadcet(fn):
    out = {}
    for line in open(fn, encoding="utf-8", errors="ignore"):
        p = line.split()
        if len(p) >= 14 and p[0].isdigit() and float(p[13]) > -90:
            out[int(p[0])] = float(p[13])
    return out
cet_x = hadcet(os.path.join(R, "hadcet_maxtemp_monthly_totals.txt"))
cet_n = hadcet(os.path.join(R, "hadcet_mintemp_monthly_totals.txt"))

# ------------------------------------------------------------------ overlap offsets and the 1984 step
def monthly_diff(k):
    a, t = [], []
    for y in range(OV1, OV2 + 1):
        for m in range(1, 13):
            mv = midas_m.get((y, m), (None, None))[k]; hv = had.get((y, m), (None, None))[k]
            if mv is not None and hv is not None:
                a.append(mv - hv); t.append(y + (m - 0.5) / 12)
    return np.array(a), np.array(t)
ov = {}
for name, k in (("tmax", 0), ("tmin", 1)):
    d, t = monthly_diff(k)
    early, late = d[t < 1984], d[t >= 1984]
    step = float(late.mean() - early.mean())
    se = math.sqrt(early.var(ddof=1) / len(early) + late.var(ddof=1) / len(late))
    ov[name] = {"n_months": int(len(d)), "offset_college_minus_haduk_c": round(float(d.mean()), 3),
                "offset_1961_1983_c": round(float(early.mean()), 3), "offset_1984_1993_c": round(float(late.mean()), 3),
                "step_after_1984_c": round(step, 3), "step_se_c": round(float(se), 3), "sd_monthly_difference_c": round(float(d.std(ddof=1)), 3),
                "r_monthly": round(float(np.corrcoef(d + np.array([had[(int(x), int((x % 1) * 12) + 1)][k] for x in t]),
                                                     [had[(int(x), int((x % 1) * 12) + 1)][k] for x in t])[0, 1]), 4)}
OFF = (ov["tmax"]["offset_college_minus_haduk_c"], ov["tmin"]["offset_college_minus_haduk_c"])
OFF_EARLY = (ov["tmax"]["offset_1961_1983_c"], ov["tmin"]["offset_1961_1983_c"])
STEP = (ov["tmax"]["step_after_1984_c"], ov["tmin"]["step_after_1984_c"])

# ------------------------------------------------------------------ annual table
rows = []
for y in range(1865, LAST + 1):
    meas, src = (None, None), ""
    if 1865 <= y <= 1883 and vic.get(y, (None, None))[0] is not None:
        meas, src = vic[y], "Marlborough College NHS tables (1865-1883)"
    elif y in mwr85:
        meas, src = mwr85[y], "Met Office MWR (1884-1885)"
    elif y in mwr05 and mwr05[y][0] is not None:
        meas, src = mwr05[y], "Met Office MWR (1905-1920)"
    elif y in midas_a and y <= 1993:
        meas, src = midas_a[y], "Marlborough College (CEDA MIDAS 00891)"
    hx, hn = had_year(y, 0), had_year(y, 1)
    tx = tn = px = pn = None
    if meas[0] is not None:
        tx, tn = meas
        px, pn = (tx - STEP[0], tn - STEP[1]) if y >= 1984 else (tx, tn)
    elif y > OV2 and hx is not None:
        tx, tn = hx + OFF[0], hn + OFF[1]
        px, pn = hx + OFF_EARLY[0], hn + OFF_EARLY[1]
        src = "Met Office HadUK-Grid, adjusted to Marlborough College"
    f = lambda v: "" if v is None else f"{v:.2f}"
    rows.append({"year": y, "tmax_c": f(tx), "tmin_c": f(tn), "source": src,
                 "tmax_c_pre1984_site": f(px), "tmin_c_pre1984_site": f(pn),
                 "haduk_cell_tmax_c": f(hx), "haduk_cell_tmin_c": f(hn),
                 "hadcet_tmax_c": f(cet_x.get(y)), "hadcet_tmin_c": f(cet_n.get(y))})
out_annual = os.path.join(D, "marlborough_maxmin_annual_1865_2025.csv")
with open(out_annual, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

col = lambda name: {r["year"]: num(r[name]) for r in rows if num(r[name]) is not None}
S = {k: col(k) for k in ("tmax_c", "tmin_c", "tmax_c_pre1984_site", "tmin_c_pre1984_site", "haduk_cell_tmax_c", "haduk_cell_tmin_c", "hadcet_tmax_c", "hadcet_tmin_c")}

# ------------------------------------------------------------------ statistics
def trend(xs, ys):
    xs, ys = np.array(xs, float), np.array(ys, float)
    lr = stats.linregress(xs, ys)
    res = ys - (lr.intercept + lr.slope * xs)
    idx = {int(x): e for x, e in zip(xs, res)}
    pairs = [(idx[k], idx[k + 1]) for k in idx if k + 1 in idx]
    r1 = max(float(np.corrcoef(*zip(*pairs))[0, 1]), 0.0) if len(pairs) > 5 else 0.0
    n = len(xs); neff = n * (1 - r1) / (1 + r1)
    se = lr.stderr * math.sqrt((n - 2) / max(neff - 2, 1)); tcrit = stats.t.ppf(0.975, max(neff - 2, 1))
    return {"n_years": n, "per_decade": round(lr.slope * 10, 3), "ci95_low": round((lr.slope - tcrit * se) * 10, 3), "ci95_high": round((lr.slope + tcrit * se) * 10, 3)}

def pair_series(kx, kn, y1, y2):
    ys = [y for y in range(y1, y2 + 1) if y in S[kx] and y in S[kn]]
    return ys, [S[kx][y] for y in ys], [S[kn][y] for y in ys]

SETS = {"haduk_cell": ("haduk_cell_tmax_c", "haduk_cell_tmin_c"), "hadcet": ("hadcet_tmax_c", "hadcet_tmin_c"),
        "college_equiv": ("tmax_c", "tmin_c"), "college_equiv_pre1984_site": ("tmax_c_pre1984_site", "tmin_c_pre1984_site")}
SPANS = {"haduk_cell": [(1884, 2025), (1921, 2025), (1961, 2025), (1994, 2025)],
         "hadcet": [(1878, 2025), (1921, 2025), (1961, 2025), (1994, 2025)],
         "college_equiv": [(1921, 2025), (1961, 2025)], "college_equiv_pre1984_site": [(1921, 2025), (1961, 2025)]}
trends = {}
for name, (kx, kn) in SETS.items():
    trends[name] = {}
    for y1, y2 in SPANS[name]:
        ys, xv, nv = pair_series(kx, kn, y1, y2)
        trends[name][f"{y1}-{y2}"] = {"tmax": trend(ys, xv), "tmin": trend(ys, nv), "dtr": trend(ys, [a - b for a, b in zip(xv, nv)])}

PERIODS = [(1884, 1913), (1921, 1950), (1951, 1980), (1981, 2010), (1996, 2025)]
means = {}
for name, (kx, kn) in SETS.items():
    means[name] = {}
    for y1, y2 in PERIODS + [(1878, 1907), (1966, 1983), (1984, 1993)]:
        ys, xv, nv = pair_series(kx, kn, y1, y2)
        if len(ys) >= 8:
            means[name][f"{y1}-{y2}"] = {"n_years": len(ys), "tmax": round(float(np.mean(xv)), 2), "tmin": round(float(np.mean(nv)), 2)}
# College as measured (no HadUK years), for the user's periods
meas_only = {y: (S["tmax_c"][y], S["tmin_c"][y]) for y in S["tmax_c"] if y <= 1993 and y in S["tmin_c"]}
means["college_measured_1921_1993"] = {}
for y1, y2 in ((1921, 1950), (1951, 1980), (1966, 1983), (1984, 1993)):
    ys = [y for y in meas_only if y1 <= y <= y2]
    means["college_measured_1921_1993"][f"{y1}-{y2}"] = {"n_years": len(ys), "tmax": round(float(np.mean([meas_only[y][0] for y in ys])), 2),
                                                          "tmin": round(float(np.mean([meas_only[y][1] for y in ys])), 2)}

# College minus HadUK cell, by era: is the early record on the same footing as the modern one?
eras = [("MWR/Glaisher era 1884-1885", 1884, 1885), ("MWR 1905-1920", 1905, 1920), ("Stevenson screen 1921-1950", 1921, 1950),
        ("1951-1983", 1951, 1983), ("after the 1984 move, 1984-1993", 1984, 1993)]
era_off = {}
for lab, y1, y2 in eras:
    ys = [y for y in range(y1, y2 + 1) if y in meas_only and y in S["haduk_cell_tmax_c"]]
    era_off[lab] = {"n_years": len(ys), "tmax": round(float(np.mean([meas_only[y][0] - S["haduk_cell_tmax_c"][y] for y in ys])), 2),
                    "tmin": round(float(np.mean([meas_only[y][1] - S["haduk_cell_tmin_c"][y] for y in ys])), 2)} if ys else None

def change(name, a, b):
    m = means[name]; A, B = m[a], m[b]
    return {"from": a, "to": b, "tmax": round(B["tmax"] - A["tmax"], 2), "tmin": round(B["tmin"] - A["tmin"], 2)}
changes = {"haduk_cell": [change("haduk_cell", "1884-1913", "1996-2025"), change("haduk_cell", "1921-1950", "1996-2025"), change("haduk_cell", "1951-1980", "1996-2025")],
           "hadcet": [change("hadcet", "1878-1907", "1996-2025"), change("hadcet", "1921-1950", "1996-2025"), change("hadcet", "1951-1980", "1996-2025")]}
summary = {"grid": "HadUK-Grid v1.3.2.ceda, 1 km, monthly; cell nearest 51.416 N, 1.735 W (MIDAS 00891)",
           "overlap": f"{OV1}-{OV2}", "overlap_stats": ov,
           "offsets_applied": {"tmax_c": OFF[0], "tmin_c": OFF[1]},
           "offsets_pre1984_site_applied_from_1994": {"tmax_c": OFF_EARLY[0], "tmin_c": OFF_EARLY[1]},
           "step_removed_from_1984_readings": {"tmax_c": STEP[0], "tmin_c": STEP[1]},
           "years_with_data": {k: len(v) for k, v in S.items()},
           "college_minus_haduk_by_era": era_off, "period_means": means, "changes_between_period_means": changes, "trends_c_per_decade": trends,
           "note": ("HadUK-Grid used College observations until the station closed, so agreement in 1961-1993 is not an independent test; "
                    "before 1921 the early readings were not made in a Stevenson screen and are not adjusted for exposure. "
                    "HadCET covers central England and is a national check, not a Marlborough series.")}
with open(os.path.join(D, "marlborough_maxmin_summary.json"), "w", encoding="utf-8") as fh:
    json.dump(summary, fh, indent=1)

# ------------------------------------------------------------------ chart
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def loess(xs, ys, span=0.3):
    xs, ys = np.array(xs, float), np.array(ys, float); n = len(xs); k = max(int(math.ceil(span * n)), 3); out = []
    for x0 in xs:
        d = np.abs(xs - x0); h = np.sort(d)[k - 1] or 1.0
        w = np.clip(1 - (d / h) ** 3, 0, None) ** 3
        W = np.sqrt(w); A = np.vstack([np.ones(n), xs - x0]).T * W[:, None]
        beta = np.linalg.lstsq(A, ys * W, rcond=None)[0]; out.append(beta[0])
    return np.array(out)

HOT, COLD = "#c2410c", "#1d4ed8"
fig, (a1, a2) = plt.subplots(2, 1, figsize=(10.5, 7.2), gridspec_kw={"height_ratios": [3, 1.4]}, sharex=True)
for ax in (a1, a2):
    ax.grid(True, ls=":", alpha=0.4); ax.spines[["top", "right"]].set_visible(False)
yrs_h = sorted(S["haduk_cell_tmax_c"])
for key, c, lab in (("haduk_cell_tmax_c", HOT, "Days: mean daily maximum"), ("haduk_cell_tmin_c", COLD, "Nights: mean daily minimum")):
    ys = [S[key][y] for y in yrs_h]
    a1.plot(yrs_h, ys, color=c, lw=0.9, alpha=0.55, label=f"{lab}, HadUK-Grid cell, each year")
    a1.plot(yrs_h, loess(yrs_h, ys), color=c, lw=2.8, label=f"{lab}, smooth curve")
for key, c in (("tmax_c", HOT), ("tmin_c", COLD)):
    yy = sorted(S[key]); a1.plot(yy, [S[key][y] for y in yy], "o", ms=3, mfc="none", mec=c, mew=0.8,
                                 label="College thermometers and adjusted grid (" + ("max" if key == "tmax_c" else "min") + "), each year")
a1.set_ylabel("Mean annual temperature (°C)")
a1.set_title("Days and nights at Marlborough, 1865–2025: mean daily maximum and minimum", fontsize=12, loc="left")
a1.legend(frameon=False, fontsize=7.8, ncol=2, loc="lower right")
dyrs = sorted(S["haduk_cell_tmax_c"]); dtr = [S["haduk_cell_tmax_c"][y] - S["haduk_cell_tmin_c"][y] for y in dyrs]
a2.plot(dyrs, dtr, color="#475569", lw=0.9, alpha=0.6, label="Gap between day and night (maximum minus minimum), each year")
a2.plot(dyrs, loess(dyrs, dtr), color="#0f172a", lw=2.6, label="Gap, smooth curve")
cy = sorted(set(cet_x) & set(cet_n)); a2.plot(cy, [cet_x[y] - cet_n[y] for y in cy], color="#94a3b8", lw=1.4, ls="--", label="Central England (HadCET) gap, each year")
a2.set_ylabel("Day minus night (°C)"); a2.legend(frameon=False, fontsize=7.8, loc="upper left")
fig.text(0.01, 0.005, "Sources: Met Office HadUK-Grid 1 km cell at the College; College observations (CEDA MIDAS 00891, MCNHS, Met Office MWR); Met Office HadCET.", fontsize=7, color="#555")
fig.tight_layout(rect=(0, 0.02, 1, 1))
fig.savefig(os.path.join(C, "fig10_marlborough_max_min.png"), dpi=170, facecolor="white"); plt.close(fig)

print(json.dumps({k: summary[k] for k in ("overlap_stats", "offsets_applied", "step_removed_from_1984_readings", "years_with_data", "college_minus_haduk_by_era")}, indent=1))
print(json.dumps(summary["period_means"], indent=1)); print(json.dumps(summary["changes_between_period_means"], indent=1)); print(json.dumps(summary["trends_c_per_decade"], indent=1))
print("wrote", out_annual)
