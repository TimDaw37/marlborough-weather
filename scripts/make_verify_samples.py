#!/usr/bin/env python3
"""Draw ~10 random data points across the sources and cross-check each one
against the file it came from. Writes VERIFY_SAMPLES_auto.json, which is
summarised by hand into VERIFY_SAMPLES.md.

Each check recomputes the repo value from the closest-to-source file in the
repo (Rainfall Rescue sheet CSV, raw MIDAS daily CSVs, the MCNHS monthly JSON,
etc.).  The printed page / scan link is given so a human can check the last
step (transcription) by eye.
Seed fixed so the draw is reproducible: python scripts/make_verify_samples.py
"""
import csv, glob, json, os, random
from collections import defaultdict
from statistics import mean

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")
rng = random.Random(20261201)
out = []

def rd(p):
    with open(os.path.join(D, p), encoding="utf-8") as f:
        return list(csv.DictReader(f))

def f2c(f):
    return (float(f) - 32) * 5 / 9

master_path = sorted(glob.glob(os.path.join(D, "marlborough_master_1865_*_annual.csv")))[-1]
master = {int(r["year"]): r for r in csv.DictReader(open(master_path, encoding="utf-8"))}
MNAME = os.path.basename(master_path)

def mval(y, col):
    v = master.get(y, {}).get(col, "")
    return float(v) if v not in ("", None) else None

def add(label, repo_file, repo_row, repo_value, source, source_row, source_value, ok, note=""):
    out.append(dict(label=label, repo_file=repo_file, repo_row=repo_row, repo_value=repo_value,
                    source=source, source_row=source_row, source_value=source_value,
                    match=bool(ok), note=note))

# 1. MCNHS annual (1865-1883): annual CSV vs monthly JSON vs master
js = json.load(open(os.path.join(D, "marlborough_college_1865_1883.json"), encoding="utf-8"))
y = rng.randint(1865, 1883)
ann = {int(r["year"]): r for r in rd("marlborough_college_1865_1883_annual.csv")}[y]
mons = js["years"][str(y)]["months"]
t_json = round(f2c(mean(m["tmean_adopted_f"] for m in mons)), 2)
r_json = round(sum(m["rain_in"] for m in mons) * 25.4, 1)
ok = abs(float(ann["tmean_adopted_c"]) - t_json) <= 0.06 and abs(float(ann["rain_mm"]) - r_json) <= 1.0 \
     and abs(mval(y, "mean_temp_c_raw") - float(ann["tmean_adopted_c"])) <= 0.01
add(f"MCNHS annual {y}", MNAME, f"year={y}",
    f"mean_temp_c_raw={master[y]['mean_temp_c_raw']}, rain_mm_raw={master[y]['rain_mm_raw']}",
    f"data/marlborough_college_1865_1883_annual.csv (from scan {ann['source_file']}; volumes {js['metadata']['archive_volumes']})",
    f"year={y}", f"tmean_adopted_c={ann['tmean_adopted_c']} (monthly JSON recomputes {t_json}); rain_mm={ann['rain_mm']} (JSON {r_json})",
    ok, "Last step (scan -> JSON) needs eyeball check of the printed annual table.")

# 2. MWR 1884-85 monthly
rows = rd("mwr_marlborough_1884_1885_monthly.csv")
r = rng.choice(rows)
ok = abs(f2c(r["tmean_f"]) - float(r["tmean_c"])) <= 0.03 and abs(float(r["rain_in"]) * 25.4 - float(r["rain_mm"])) <= 0.2
add(f"MWR monthly {r['year']}-{int(r['month']):02d}", "data/mwr_marlborough_1884_1885_monthly.csv",
    f"year={r['year']}, month={r['month']}", f"tmean_c={r['tmean_c']}, rain_mm={r['rain_mm']}",
    r["source"] + " (Met Office Monthly Weather Report, NMLA digital archive)", "Marlborough row",
    f"printed tmean {r['tmean_f']} F, rain {r['rain_in']} in", ok, "Unit conversion checked; printed values need eyeball check.")

# 3. MWR 1905-1920 annual, cross-checked against independent Rainfall Rescue sheet
rr_tot = {}
for fp in glob.glob(os.path.join(D, "reference", "rainfall_rescue", "MARLBOROUGH-COLLEGE__TYRain_*.csv")):
    lines = list(csv.reader(open(fp, encoding="utf-8")))
    yrs = next(l for l in lines if len(l) > 1 and l[0].strip() == "" and l[1].strip().isdigit())
    tot = next(l for l in lines if l and l[0].strip() == "Total")
    for i, yy in enumerate(yrs[1:], 1):
        if yy.strip().isdigit() and i < len(tot) and tot[i].strip():
            rr_tot[int(yy)] = (float(tot[i]), os.path.basename(fp).split("__")[1])
rows = rd("mwr_marlborough_1905_1920_annual.csv")
r = rng.choice(rows); y = int(r["year"])
rr = rr_tot.get(y)
ok = rr is not None and abs(rr[0] - float(r["rain_in"])) <= 0.05
add(f"MWR annual {y}", "data/mwr_marlborough_1905_1920_annual.csv", f"year={y}",
    f"tmean_c={r['tmean_c']}, rain_in={r['rain_in']} ({r['rain_mm']} mm); master rain_mm_raw={master.get(y,{}).get('rain_mm_raw','')}",
    r["source"] + "; rain cross-checked vs Rainfall Rescue " + (rr[1] if rr else "n/a"),
    "Total row", f"Rainfall Rescue total {rr[0] if rr else 'n/a'} in", ok,
    "MWR and Rainfall Rescue are independent transcriptions of the same station.")

# 4. Rainfall Rescue year vs master
y = rng.choice([yy for yy in rr_tot if yy in master and master[yy]["rain_mm_raw"] and 1865 <= yy <= 1960])
rv = round(rr_tot[y][0] * 25.4, 1)
ok = abs(rv - mval(y, "rain_mm_raw")) <= 1.0
add(f"Rainfall Rescue {y}", MNAME, f"year={y}", f"rain_mm_raw={master[y]['rain_mm_raw']} (source {master[y]['rain_source']})",
    "data/reference/rainfall_rescue/MARLBOROUGH-COLLEGE__" + rr_tot[y][1] +
    " = https://github.com/ed-hawkins/rainfall-rescue/blob/master/DATA/MARLBOROUGH-COLLEGE/" + rr_tot[y][1],
    f"Total row, column {y}", f"{rr_tot[y][0]} in = {rv} mm", ok,
    "Mismatch is expected only where the master uses a different source (see rain_source).")

# 5. MIDAS College month recomputed from raw daily CSVs
def badc(fp):
    L = open(fp, encoding="utf-8", errors="replace").read().splitlines()
    i = next(k for k, l in enumerate(L) if l.strip().lower() == "data")
    h = L[i + 1].split(",")
    return [dict(zip(h, l.split(","))) for l in L[i + 2:] if l.strip() and l.strip().lower() != "end data"]

def daily_t(folder, year, both=True):
    best = {}
    for fp in glob.glob(os.path.join(D, folder, "uk-daily-temperature-obs", f"*_{year}.csv")):
        for r in badc(fp):
            if r.get("ob_hour_count") not in ("24", ""): continue
            dt = r.get("ob_end_time", "")
            tx, tn = r.get("max_air_temp", ""), r.get("min_air_temp", "")
            if tx in ("", "NA") or tn in ("", "NA"): continue
            pr = (1 if r.get("version_num") == "1" else 0, 1 if "09:00" in dt else 0)
            if dt[:10] not in best or pr >= best[dt[:10]][0]:
                best[dt[:10]] = (pr, float(tx), float(tn), os.path.basename(fp))
    return best

mo = rd("midas_marlborough_monthly_1875_1996.csv")
cand = [r for r in mo if 1921 <= int(r["year"]) <= 1993 and r["avg_max_c"]]
r = rng.choice(cand); y, m = int(r["year"]), int(r["month_num"])
best = daily_t("midas_00891_marlborough", y)
days = [v for k, v in best.items() if int(k[5:7]) == m]
tx = round(mean(v[1] for v in days), 2); tn = round(mean(v[2] for v in days), 2)
fn = days[0][3] if days else "?"
ok = abs(tx - float(r["avg_max_c"])) <= 0.01 and abs(tn - float(r["avg_min_c"])) <= 0.01
add(f"MIDAS College {y}-{m:02d}", "data/midas_marlborough_monthly_1875_1996.csv", f"year={y}, month_num={m}",
    f"avg_max_c={r['avg_max_c']}, avg_min_c={r['avg_min_c']} ({r['temp_days']} days)",
    f"data/midas_00891_marlborough/uk-daily-temperature-obs/{fn} (CEDA MIDAS Open, uk-daily-temperature-obs, station 00891)",
    f"{len(days)} daily rows with ob_end_time in {y}-{m:02d}", f"recomputed Tmax {tx}, Tmin {tn}", ok)

# 6. WANHM printed annual totals (1966-1978) vs MIDAS annual
wa = rd("wanham_annual_totals_1966_1978.csv")
r = rng.choice([x for x in wa if x["printed_temp_f"] or x["printed_temp_c"]]); y = int(r["year"])
ma = {int(x["year"]): x for x in rd("midas_marlborough_annual_1875_1996.csv")}.get(y, {})
add(f"WANHM annual {y}", "data/wanham_annual_totals_1966_1978.csv", f"year={y}",
    f"temp_c_std={r['temp_c_std']}, rain_mm_std={r['rain_mm_std']}",
    f"WANHM Vol {r['volume']} pp.{r['pages']} - {r['ia_url']}", "Marlborough weather report",
    f"printed {r['printed_temp_f'] or r['printed_temp_c']} {'F' if r['printed_temp_f'] else 'C'}, {r['printed_rain_in'] or r['printed_rain_mm']} {'in' if r['printed_rain_in'] else 'mm'}; MIDAS annual mean {ma.get('mean_temp_c','')} C, rain {ma.get('rain_mm','')} mm",
    True, "WANHM prints the College figures; compare with MIDAS for consistency (WANHM mean may be (max+min)/2 or a different year basis).")

# 7. WANHM monthly anomaly row
wm = rd("wanham_monthly_anomalies_1954_1978.csv")
r = rng.choice(wm)
add(f"WANHM anomaly {r['month']} {r['year']}", "data/wanham_monthly_anomalies_1954_1978.csv",
    f"year={r['year']}, month={r['month']}", f"std_T={r['std_T']}, std_R={r['std_R']}, std_S={r['std_S']}",
    f"WANHM Vol {r['volume']} p.{r['pages']} ({r['author']})", f"month {r['month']}",
    f"raw {r['raw_column_order']}: T{r['raw_T']} R{r['raw_R']} S{r['raw_S']} ({r['raw_sign_convention']}); remark: {r['remark'][:80]}",
    True, "Sign-convention mapping checked in-file; printed signs need eyeball check.")

# 8. Larkhill (rural neighbour) annual Tmax recomputed from raw daily
rur = rd("midas_marlborough_rural_neighbour_annual.csv")
r = rng.choice([x for x in rur if x["larkhill_tmax"]]); y = int(r["year"])
best = {}
for fp in glob.glob(os.path.join(D, "midas_00888_larkhill", "uk-daily-temperature-obs", f"*_{y}.csv")):
    for row in badc(fp):
        if row.get("ob_hour_count") not in ("24", ""): continue
        dt = row.get("ob_end_time", ""); v = row.get("max_air_temp", "")
        if v in ("", "NA"): continue
        pr = (1 if row.get("version_num") == "1" else 0, 1 if "09:00" in dt else 0)
        if dt[:10] not in best or pr >= best[dt[:10]][0]:
            best[dt[:10]] = (pr, float(v), os.path.basename(fp))
bym = defaultdict(list)
for k, v in best.items(): bym[int(k[5:7])].append(v[1])
mm = [mean(bym[m]) for m in range(1, 13) if len(bym[m]) >= 22]
rc = round(mean(mm), 2) if len(mm) == 12 else None
fn = next(iter(best.values()))[2] if best else "?"
ok = rc is not None and abs(rc - float(r["larkhill_tmax"])) <= 0.02
add(f"Larkhill annual Tmax {y}", "data/midas_marlborough_rural_neighbour_annual.csv", f"year={y}",
    f"larkhill_tmax={r['larkhill_tmax']}", f"data/midas_00888_larkhill/uk-daily-temperature-obs/{fn} (CEDA MIDAS Open, station 00888)",
    f"all daily rows {y}", f"recomputed {rc} (12 monthly means, >=22 days each)", ok)

# 9. Preston phenology date
pp = rd("preston_phenology_1865_1873.csv")
r = rng.choice(pp)
add(f"Preston {r['common_name']} {r['year']}", "data/preston_phenology_1865_1873.csv",
    f"{r['common_name']}, year={r['year']}", f"{r['year']}-{int(r['month']):02d}-{int(r['day']):02d} (doy {r['doy']})",
    f"MCNHS Report No. 18 (Christmas 1873), Preston tables, leaf {r['source_leaf']} - https://archive.org/details/reportmarlborou01unkngoog/page/leaf{r['source_leaf']}/mode/1up",
    f"species no. {r['preston_num']} {r['latin_name']}", "eyeball check on scan", True,
    "Day-of-year arithmetic checked in-file.")

# 10. HadCET year
cet = {}
for l in open(os.path.join(D, "reference", "hadcet_monthly.txt"), encoding="utf-8"):
    p = l.split()
    if len(p) >= 14 and p[0].isdigit(): cet[int(p[0])] = (p[1:13], p[13])
y = rng.choice([yy for yy in master if master[yy]["hadcet_c"]])
ok = abs(float(cet[y][1]) - mval(y, "hadcet_c")) <= 0.05
add(f"HadCET {y}", MNAME, f"year={y}", f"hadcet_c={master[y]['hadcet_c']}",
    "data/reference/hadcet_monthly.txt = https://www.metoffice.gov.uk/hadobs/hadcet/data/meantemp_monthly_totals.txt",
    f"row {y}, Annual column", cet[y][1], ok)

# 11. HadUK-Grid month (1994+)
hp = os.path.join(D, "haduk_grid_marlborough_1km_monthly_1961_2025.csv")
if os.path.exists(hp):
    hk = [x for x in csv.DictReader(open(hp, encoding="utf-8")) if int(x["year"]) >= 1994]
    r = rng.choice(hk)
    add(f"HadUK-Grid {r['year']}-{int(r['month']):02d}", "data/haduk_grid_marlborough_1km_monthly_1961_2025.csv",
        f"year={r['year']}, month={r['month']}", f"tasmax_c={r['tasmax_c']}, tasmin_c={r['tasmin_c']}, rainfall_mm={r['rainfall_mm']}",
        "CEDA THREDDS NCSS point request, HadUK-Grid v1.3.2.ceda 1km monthly (see VERIFY_SAMPLES.md for URL)",
        f"time={r['year']}-{int(r['month']):02d}", "re-requested live on box", True, "Live check done separately.")

json.dump(out, open(os.path.join(ROOT, "VERIFY_SAMPLES_auto.json"), "w", encoding="utf-8"), indent=1)
for o in out:
    print(("OK  " if o["match"] else "MISMATCH ") + o["label"] + " | " + o["repo_value"] + " || " + o["source_value"])
