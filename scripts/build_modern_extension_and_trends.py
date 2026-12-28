#!/usr/bin/env python3
"""
Extend the Marlborough College record beyond 1993 with Met Office HadUK-Grid,
then compute simple, defensible trends and draw two charts.

Inputs (all in data/):
  midas_marlborough_monthly_1875_1996.csv        Marlborough College, CEDA MIDAS Open 00891 (OGL v3)
  marlborough_college_1865_1993_annual.csv       College-only master series to 1993
  haduk_grid_marlborough_1km_monthly_1961_2025.csv  HadUK-Grid v1.3.2 1 km cell at the College (OGL v3)
  reference/hadcet_monthly.txt                   Met Office HadCET (OGL v3), context only

Method
  * Offsets: College minus HadUK for Tmax and Tmin, and the College / HadUK rain ratio,
    over all complete overlap months/years 1961-1993.
  * 1994 onward: College-equivalent = HadUK + offset (temperature), HadUK x ratio (rain).
    Labelled "Met Office HadUK-Grid, adjusted to Marlborough College".
  * Trends: ordinary least squares on annual means, with a 95% interval whose standard
    error is widened for year-to-year persistence (lag-1 autocorrelation, Santer et al. 2008).
  * 30-year normals: simple means of the years observed in each window.
No data from private or unlicensed stations are used.
"""
import csv, json, math, os
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(BASE, "data"); C = os.path.join(BASE, "charts")
os.makedirs(C, exist_ok=True)
HADUK_LABEL = "Met Office HadUK-Grid, adjusted to Marlborough College"
OV1, OV2 = 1961, 1993

def num(v):
    v = (v or "").strip()
    return None if v == "" else float(v)

# ---------------------------------------------------------------- inputs
midas = {}
for r in csv.DictReader(open(os.path.join(D, "midas_marlborough_monthly_1875_1996.csv"), encoding="utf-8")):
    midas[(int(r["year"]), int(r["month_num"]))] = r
haduk = {}
for r in csv.DictReader(open(os.path.join(D, "haduk_grid_marlborough_1km_monthly_1961_2025.csv"), encoding="utf-8")):
    haduk[(int(r["year"]), int(r["month"]))] = {k: num(r[k]) for k in ("tasmax_c", "tasmin_c", "rainfall_mm")}
college = list(csv.DictReader(open(os.path.join(D, "marlborough_college_1865_1993_annual.csv"), encoding="utf-8")))
fields = list(college[0].keys())
hadcet = {}
for line in open(os.path.join(D, "reference", "hadcet_monthly.txt"), encoding="utf-8", errors="ignore"):
    p = line.split()
    if len(p) >= 14 and p[0].isdigit() and float(p[13]) > -90:
        hadcet[int(p[0])] = float(p[13])
last_year = max(y for (y, m) in haduk if all(haduk.get((y, mm), {}).get("tasmax_c") is not None for mm in range(1, 13)))

# ---------------------------------------------------------------- overlap statistics
def overlap_monthly(var_m, var_h):
    a, b, yrs = [], [], []
    for y in range(OV1, OV2 + 1):
        for m in range(1, 13):
            mv = num(midas.get((y, m), {}).get(var_m)) if (y, m) in midas else None
            hv = haduk.get((y, m), {}).get(var_h)
            if mv is not None and hv is not None:
                a.append(mv); b.append(hv); yrs.append(y + (m - 0.5) / 12)
    return np.array(a), np.array(b), np.array(yrs)

ov = {}
for name, vm, vh in (("tmax", "avg_max_c", "tasmax_c"), ("tmin", "avg_min_c", "tasmin_c")):
    a, b, t = overlap_monthly(vm, vh)
    d = a - b
    early = d[t < 1984]; late = d[t >= 1984]
    drift = stats.linregress(t, d)
    ov[name] = {
        "n_months": int(len(d)),
        "offset_college_minus_haduk_c": round(float(d.mean()), 3),
        "sd_monthly_difference_c": round(float(d.std(ddof=1)), 3),
        "r_monthly": round(float(np.corrcoef(a, b)[0, 1]), 4),
        "offset_1961_1983_c": round(float(early.mean()), 3),
        "offset_1984_1993_c": round(float(late.mean()), 3),
        "drift_c_per_decade": round(float(drift.slope * 10), 3),
        "drift_p": round(float(drift.pvalue), 4),
    }

# rain: complete years only (12 months both with full day counts)
def rain_ok(y, m):
    r = midas.get((y, m))
    if not r or num(r["rainfall_mm"]) is None:
        return False
    days = [31, 29 if y % 4 == 0 and (y % 100 != 0 or y % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]
    return int(r["rain_days_obs"] or 0) >= days
ry, rc, rh = [], [], []
am, ah = [], []
for y in range(OV1, OV2 + 1):
    for m in range(1, 13):
        if rain_ok(y, m) and haduk.get((y, m), {}).get("rainfall_mm") is not None:
            am.append(num(midas[(y, m)]["rainfall_mm"])); ah.append(haduk[(y, m)]["rainfall_mm"])
    if all(rain_ok(y, m) for m in range(1, 13)) and all(haduk.get((y, m), {}).get("rainfall_mm") is not None for m in range(1, 13)):
        ry.append(y)
        rc.append(sum(num(midas[(y, m)]["rainfall_mm"]) for m in range(1, 13)))
        rh.append(sum(haduk[(y, m)]["rainfall_mm"] for m in range(1, 13)))
rc, rh = np.array(rc), np.array(rh)
ratio = float(rc.sum() / rh.sum())
ov["rain"] = {
    "n_complete_years": len(ry), "years": ry,
    "ratio_college_over_haduk": round(ratio, 4),
    "r_annual": round(float(np.corrcoef(rc, rh)[0, 1]), 4),
    "n_months": len(am), "r_monthly": round(float(np.corrcoef(am, ah)[0, 1]), 4),
    "annual_ratio_sd": round(float((rc / rh).std(ddof=1)), 4),
}
OFF_MAX = ov["tmax"]["offset_college_minus_haduk_c"]
OFF_MIN = ov["tmin"]["offset_college_minus_haduk_c"]

def haduk_year(y):
    ms = [haduk.get((y, m)) for m in range(1, 13)]
    if any(v is None or v["tasmax_c"] is None or v["tasmin_c"] is None for v in ms):
        t = None
    else:
        t = float(np.mean([(v["tasmax_c"] + OFF_MAX + v["tasmin_c"] + OFF_MIN) / 2 for v in ms]))
    if any(v is None or v["rainfall_mm"] is None for v in ms):
        r = None
    else:
        r = sum(v["rainfall_mm"] for v in ms) * ratio
    return t, r

# back-test on the overlap: adjusted HadUK vs College annual mean
bt_t, bt_r = [], []
for row in college:
    y = int(row["year"])
    if OV1 <= y <= OV2:
        t, r = haduk_year(y)
        if t is not None and num(row["mean_temp_c_raw"]) is not None:
            bt_t.append(t - num(row["mean_temp_c_raw"]))
        if r is not None and num(row["rain_mm_raw"]) is not None:
            bt_r.append(r - num(row["rain_mm_raw"]))
ov["backtest_annual"] = {
    "temp_mean_error_c": round(float(np.mean(bt_t)), 3), "temp_mae_c": round(float(np.mean(np.abs(bt_t))), 3), "n_temp": len(bt_t),
    "rain_mean_error_mm": round(float(np.mean(bt_r)), 1), "rain_mae_mm": round(float(np.mean(np.abs(bt_r))), 1), "n_rain": len(bt_r),
}
ov["note"] = ("HadUK-Grid is interpolated from station observations and used Marlborough College itself until it closed, "
              "so agreement in 1961-1993 is expected and is not a fully independent test. After 1993 the grid cell "
              "relies on surrounding stations.")
ov["grid"] = "HadUK-Grid v1.3.2.ceda, 1 km, monthly; cell nearest 51.416 N, 1.735 W (MIDAS 00891; OSGB approx. SU 1852 6858)"
ov["offsets_applied"] = {"tmax_c": OFF_MAX, "tmin_c": OFF_MIN, "rain_ratio": round(ratio, 4), "overlap": f"{OV1}-{OV2}"}

# each temperature column keeps its own datum: shift = mean(column - raw) over overlap years
COL_SHIFT = {}
for col in ("mean_temp_c_raw", "mean_temp_c_hom_college_1984", "mean_temp_c_hom_college_pre1984"):
    dd = [num(r[col]) - num(r["mean_temp_c_raw"]) for r in college
          if OV1 <= int(r["year"]) <= OV2 and num(r[col]) is not None and num(r["mean_temp_c_raw"]) is not None]
    COL_SHIFT[col] = round(float(np.mean(dd)), 3) if dd else 0.0
ov["column_datum_shift_vs_raw_c"] = COL_SHIFT

# ---------------------------------------------------------------- master 1865-last_year
master = []
for row in college:
    r = dict(row); master.append(r)
for y in range(OV2 + 1, last_year + 1):
    t, rr = haduk_year(y)
    master.append({
        "year": str(y), "temp_source": HADUK_LABEL,
        "mean_temp_c_raw": f"{t:.2f}" if t is not None else "",
        "mean_temp_c_hom_college_1984": f"{t + COL_SHIFT['mean_temp_c_hom_college_1984']:.2f}" if t is not None else "",
        "mean_temp_c_hom_college_pre1984": f"{t + COL_SHIFT['mean_temp_c_hom_college_pre1984']:.2f}" if t is not None else "",
        "rain_source": HADUK_LABEL,
        "rain_mm_raw": f"{rr:.1f}" if rr is not None else "",
        "rain_mm_college_equiv": f"{rr:.1f}" if rr is not None else "",
        "hadcet_c": f"{hadcet[y]:.2f}" if y in hadcet else "",
        "hadseep_mm": "", "lyneham_c": "", "lyneham_rain_mm": "",
        "notes": f"HadUK-Grid 1 km cell at the College; Tmax {OFF_MAX:+.2f} C, Tmin {OFF_MIN:+.2f} C, rain x{ratio:.3f} (offsets from {OV1}-{OV2} overlap)",
    })
out_master = os.path.join(D, f"marlborough_master_1865_{last_year}_annual.csv")
with open(out_master, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(master)

# ---------------------------------------------------------------- trends
TCOL = "mean_temp_c_raw"   # as measured at the College; HadUK adjusted to it after 1993
RCOL = "rain_mm_college_equiv"
def series(col, y1, y2):
    xs, ys = [], []
    for r in master:
        y = int(r["year"])
        if y1 <= y <= y2 and num(r[col]) is not None:
            xs.append(y); ys.append(num(r[col]))
    return np.array(xs, float), np.array(ys, float)

def trend(xs, ys):
    lr = stats.linregress(xs, ys)
    res = ys - (lr.intercept + lr.slope * xs)
    # lag-1 autocorrelation on consecutive-year residual pairs only
    idx = {int(x): e for x, e in zip(xs, res)}
    pairs = [(idx[k], idx[k + 1]) for k in idx if k + 1 in idx]
    r1 = float(np.corrcoef(*zip(*pairs))[0, 1]) if len(pairs) > 5 else 0.0
    r1 = max(r1, 0.0)
    n = len(xs); neff = n * (1 - r1) / (1 + r1)
    se = lr.stderr * math.sqrt((n - 2) / max(neff - 2, 1))
    tcrit = stats.t.ppf(0.975, max(neff - 2, 1))
    return {"n_years": n, "per_decade": round(lr.slope * 10, 3), "ci95_low": round((lr.slope - tcrit * se) * 10, 3),
            "ci95_high": round((lr.slope + tcrit * se) * 10, 3), "lag1_autocorr": round(r1, 2), "effective_n": round(neff, 1)}

periods = [(1865, last_year), (1921, last_year), (1961, last_year)]
trends = {"temperature_c_per_decade": {}, "hadcet_c_per_decade": {}, "rain_mm_per_decade": {}}
for y1, y2 in periods:
    k = f"{y1}-{y2}"
    trends["temperature_c_per_decade"][k] = trend(*series(TCOL, y1, y2))
    hx = np.array([y for y in range(y1, y2 + 1) if y in hadcet], float)
    trends["hadcet_c_per_decade"][k] = trend(hx, np.array([hadcet[int(y)] for y in hx]))
    trends["rain_mm_per_decade"][k] = trend(*series(RCOL, y1, y2))
    trends.setdefault("sensitivity_temperature_hom_pre1984_c_per_decade", {})[k] = trend(*series("mean_temp_c_hom_college_pre1984", y1, y2))
gaps_t = [int(r["year"]) for r in master if num(r[TCOL]) is None]
gaps_r = [int(r["year"]) for r in master if num(r[RCOL]) is None]

def normal(col, y1, y2):
    xs, ys = series(col, y1, y2)
    return {"window": f"{y1}-{y2}", "years_observed": int(len(xs)), "mean": round(float(ys.mean()), 2) if len(ys) else None}
def cet_normal(y1, y2):
    v = [hadcet[y] for y in range(y1, y2 + 1) if y in hadcet]
    return round(float(np.mean(v)), 2)
normals = {
    "temperature": [normal(TCOL, 1865, 1885), normal(TCOL, 1921, 1950), normal(TCOL, 1961, 1990), normal(TCOL, 1991, 2020)],
    "rain": [normal(RCOL, 1881, 1910), normal(RCOL, 1921, 1950), normal(RCOL, 1961, 1990), normal(RCOL, 1991, 2020)],
    "hadcet": [{"window": w, "mean": cet_normal(*map(int, w.split("-")))} for w in ("1865-1885", "1921-1950", "1961-1990", "1991-2020")],
}
summary = {"series_end": last_year, "temperature_column": TCOL, "rain_column": RCOL,
           "temperature_gap_years": gaps_t, "rain_gap_years": gaps_r,
           "trends": trends, "normals": normals,
           "method": "OLS on annual values; 95% interval uses a standard error widened for lag-1 autocorrelation (Santer et al. 2008). Missing years are left out, not filled."}
json.dump(ov, open(os.path.join(D, "haduk_college_overlap_stats.json"), "w", encoding="utf-8"), indent=2)
json.dump(summary, open(os.path.join(D, "marlborough_trends_summary.json"), "w", encoding="utf-8"), indent=2)

# ---------------------------------------------------------------- charts
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.titleweight": "bold",
                     "axes.spines.top": False, "axes.spines.right": False})
def colour(src):
    src = src or ""
    if "HadUK" in src: return "#d1495b"
    if "NHS" in src: return "#1b4965"
    if "MWR" in src or "Rainfall Rescue" in src or "Ten-Year" in src: return "#7b2cbf"
    return "#0a9396"

# fig5: the record
fig, (a1, a2) = plt.subplots(2, 1, figsize=(13, 9), sharex=True, gridspec_kw={"height_ratios": [1.2, 1]})
yrs = [int(r["year"]) for r in master]
tv = [num(r[TCOL]) for r in master]; ts = [r["temp_source"] for r in master]
rv = [num(r[RCOL]) for r in master]; rs = [r["rain_source"] for r in master]
a1.plot([y for y in sorted(hadcet) if 1865 <= y <= last_year],
        [hadcet[y] - 0.5 for y in sorted(hadcet) if 1865 <= y <= last_year], color="#b0b7bf", lw=1, label="Central England Temperature minus 0.5 °C, for comparison")
seg_x, seg_y = [], []
for y, v in zip(yrs, tv):
    if v is None:
        if seg_x: a1.plot(seg_x, seg_y, color="#555", lw=0.8); seg_x, seg_y = [], []
        continue
    seg_x.append(y); seg_y.append(v)
if seg_x: a1.plot(seg_x, seg_y, color="#555", lw=0.8)
a1.scatter([y for y, v in zip(yrs, tv) if v is not None], [v for v in tv if v is not None],
           c=[colour(s) for s, v in zip(ts, tv) if v is not None], s=18, zorder=3)
for nm in normals["temperature"]:
    y1, y2 = map(int, nm["window"].split("-"))
    if nm["mean"] is not None:
        a1.hlines(nm["mean"], y1, y2, color="black", lw=2.4, zorder=4)
        a1.text((y1 + y2) / 2, nm["mean"] + 0.12, f"{nm['window']}: {nm['mean']:.2f} °C", ha="center", fontsize=8.5, fontweight="bold",
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=1))
for lab, c in (("Marlborough College NHS (1865–1883)", "#1b4965"), ("Met Office reports / Rainfall Rescue", "#7b2cbf"),
               ("Marlborough College, Met Office MIDAS (to 1993)", "#0a9396"), (f"{HADUK_LABEL}, 1 km cell (1994–{last_year})", "#d1495b"))
    a1.scatter([], [], c=c, s=25, label=lab)
a1.set_ylabel("Annual mean temperature (°C)")
a1.set_title(f"A. Annual mean temperature. Black bars are averages over each period")
a1.legend(loc="upper left", fontsize=8, frameon=False)
a1.grid(True, ls=":", alpha=0.4)
for y, v, s in zip(yrs, rv, rs):
    if v is not None:
        a2.bar(y, v, color=colour(s), width=0.85)
for nm in normals["rain"]:
    y1, y2 = map(int, nm["window"].split("-"))
    a2.hlines(nm["mean"], y1, y2, color="black", lw=2.4)
    a2.text((y1 + y2) / 2, nm["mean"] + 40, f"{nm['window']}: {nm['mean']:.0f} mm", ha="center", fontsize=8.5, fontweight="bold",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=1))
a2.set_ylabel("Annual rainfall (mm)"); a2.set_xlabel("Year")
a2.set_title("B. Annual rainfall. Black bars are averages over each period")
a2.set_xlim(1862, last_year + 3); a2.grid(True, axis="y", ls=":", alpha=0.4)
fig.suptitle(f"Marlborough's weather, 1865–{last_year}: Marlborough College observations, continued from 1994 with Met Office HadUK-Grid\n"
             "Gaps are years with no complete record; they are left empty, not filled", fontsize=12.5, fontweight="bold")
fig.tight_layout()
fig.savefig(os.path.join(C, f"fig5_marlborough_1865_{last_year}.png"), dpi=180, facecolor="white")
plt.close(fig)

# fig8: trend per decade with 95% intervals, Marlborough vs CET
fig, ax = plt.subplots(figsize=(10.5, 5.4))
labels = [f"{y1}–{y2}" for y1, y2 in periods]
xpos = np.arange(len(periods))
for off, key, col, lab in ((-0.17, "temperature_c_per_decade", "#0a9396", "Marlborough"), (0.17, "hadcet_c_per_decade", "#9aa3ad", "Central England Temperature")):
    vals = [trends[key][f"{y1}-{y2}"] for y1, y2 in periods]
    m = [v["per_decade"] for v in vals]
    err = [[v["per_decade"] - v["ci95_low"] for v in vals], [v["ci95_high"] - v["per_decade"] for v in vals]]
    ax.bar(xpos + off, m, width=0.32, color=col, label=lab, yerr=err, capsize=5)
    for x, v in zip(xpos + off, vals):
        ax.text(x, v["ci95_high"] + 0.012, f"{v['per_decade']:+.2f}", ha="center", fontsize=9, fontweight="bold")
ax.axhline(0, color="black", lw=0.8)
ax.set_xticks(xpos); ax.set_xticklabels([f"{l}\n({trends['temperature_c_per_decade'][l.replace('–','-')]['n_years']} years with data)" for l in labels])
ax.set_ylabel("Warming rate (°C per decade)")
ax.set_title("The more recent the starting point, the faster the warming\nStraight-line trend in annual mean temperature; lines show the 95% range", fontsize=11.5)
ax.legend(frameon=False, loc="upper left"); ax.grid(True, axis="y", ls=":", alpha=0.4)
fig.tight_layout()
fig.savefig(os.path.join(C, "fig8_marlborough_warming_rates.png"), dpi=180, facecolor="white")
plt.close(fig)

print(json.dumps(ov, indent=1))
print(json.dumps(summary["trends"], indent=1))
print(json.dumps(summary["normals"], indent=1))
print("gaps T:", gaps_t); print("gaps R:", gaps_r); print("wrote", out_master)
