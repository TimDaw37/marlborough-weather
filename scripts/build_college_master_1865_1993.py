#!/usr/bin/env python3
"""
Rebuild data/marlborough_college_1865_1993_annual.csv (the College-only annual master
series, 1865-1993) from public inputs only.

Inputs (all in this repository, except the raw MIDAS daily rainfall files, which you
fetch yourself with scripts/download_midas_station_polite.py):
  data/marlborough_college_1865_1883_annual.csv      Victorian NHS annual values (adopted mean)
  data/mwr_marlborough_1884_1885_monthly.csv         Met Office MWR 1884-85, monthly
  data/mwr_marlborough_1905_1920_annual.csv          Met Office MWR 1905-20, annual
  data/midas_marlborough_monthly_1875_1996.csv       MIDAS 00891 monthly temperature summary
  data/midas_00891_marlborough/uk-daily-rain-obs/    raw MIDAS daily rainfall (NOT in repo)
  data/reference/rainfall_rescue/*.csv               Rainfall Rescue Ten-Year Sheets (CC-BY 4.0)
  data/wanham_annual_totals_1966_1978.csv            WANHM printed annual totals
  data/reference/hadcet_monthly.txt, HadSEEP_monthly_totals.txt, lyneham_monthly_1960_2026.csv

Rules (see METHODS.md):
  Temperature  1865-83 Victorian adopted mean; 1884-85 MWR Table II mean (hom = raw - 0.369 C
               Glaisher-stand reduction); 1886-1993 MIDAS where all 12 months exist (>= 24 daily values each), else
               MWR 1905-20 annual; otherwise blank.
               Column ..._hom_college_pre1984 additionally subtracts 0.145 C for 1984-93
               (Lyneham-based estimate of the College site/instrument step in 1984).
  Rainfall     1865-83 Victorian; 1884-85 MWR; 1886 and 1900 Rainfall Rescue with the missing
               months bridged from Mildenhall x 1.0476; 1887-1920 Rainfall Rescue (preferred
               over MWR); 1921-93 MIDAS daily rain with the observation day taken as
               ob_date - 1 day, only where each of the 12 months has >= 25 daily values
               (1960 exempt), with three proven MIDAS defects replaced from the Ten-Year
               Sheets (Aug 1932, Jun 1951, all of 1960); where MIDAS is incomplete use WANHM
               printed totals (1966-78), then Rainfall Rescue (1924); otherwise blank.
Usage:  python scripts/build_college_master_1865_1993.py [--out PATH] [--check]
"""
import argparse, csv, glob, os, sys
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")
REF = os.path.join(D, "reference")
RR = os.path.join(REF, "rainfall_rescue")
MIDAS_RAIN = os.path.join(D, "midas_00891_marlborough", "uk-daily-rain-obs")

GLAISHER_REDUCTION_C = 0.369      # 1884-85 MWR means reduced to the 1865-83 adopted-mean basis
PRE1984_STEP_C = 0.145            # College 1984 site/instrument step (Lyneham-based estimate)
MILDENHALL_RATIO = 1.0476         # College / Mildenhall monthly rain ratio (54 years, r = 0.978)
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]

NOTES = {
    1870: "Dec 1870 min/adopted temp missing on Victorian table",
    1875: "Verified vs CEDA MIDAS 1875 (raw Tmax/Tmin mean matches to 0.003 C, rain within 1.2 mm)",
    1884: "Direct Marlborough College 12-mo MWR Table II; -0.369 C Glaisher reduction applied to match 1865-1883 Adopted Mean",
    1885: "Direct Marlborough College 12-mo MWR Table II; -0.369 C Glaisher reduction applied to match 1865-1883 Adopted Mean",
    1886: "College gauge paused Jan-Feb 1886 after Preston's departure; bridged from Mildenhall (2.5 km E, x1.0476)",
    1900: "Feb 1900 blank on College Ten-Year Sheet; bridged from Mildenhall (2.5 km E, x1.0476)",
    1924: "MIDAS 1924 incomplete rain; complete 12-mo total from official Ten-Year Sheet",
    1932: "MIDAS Aug 1932 1/2.54 bug (26.2 mm) replaced by Ten-Year Sheet 2.62 in (66.5 mm)",
    1951: "MIDAS Jun 1951 zero-fill bug (0.0 mm) replaced by Ten-Year Sheet 0.95 in (24.1 mm)",
    1960: "MIDAS 1960 full-yr 1/2.54 bug (438.8 mm) replaced by Ten-Year Sheet 43.71 in (1,110.2 mm)",
    1967: "MIDAS 1967 incomplete rain (11/12 mo); complete 12-mo total preserved by WANHM",
    1968: "MIDAS 1968 incomplete rain (11/12 mo); complete 12-mo total preserved by WANHM",
    1978: "MIDAS 1978 incomplete rain (8/12 mo); complete 12-mo total preserved by WANHM",
    1989: "MIDAS 00891 missing August 1989; no complete annual mean published",
}
FIELDS = ["year", "temp_source", "mean_temp_c_raw", "mean_temp_c_hom_college_1984",
          "mean_temp_c_hom_college_pre1984", "rain_source", "rain_mm_raw",
          "rain_mm_college_equiv", "hadcet_c", "hadseep_mm", "lyneham_c",
          "lyneham_rain_mm", "notes"]


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def num(x):
    return float(x) if x not in ("", None, "NA") else None


def parse_rr(fn):
    with open(os.path.join(RR, fn), newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    yr_cols = {ci: int(c.strip()) for ci, c in enumerate(rows[4]) if c.strip().isdigit()}
    data = {yr: {} for yr in yr_cols.values()}
    for r in rows[5:17]:
        mi = MONTHS.index(r[0].strip()) + 1
        for ci, yr in yr_cols.items():
            if ci < len(r) and r[ci].strip():
                data[yr][mi] = float(r[ci].strip()) * 25.4      # inches -> mm
    return data


def midas_daily_rain():
    """Monthly rain totals and daily-value counts from raw MIDAS daily files (ob_date - 1 day)."""
    files = sorted(glob.glob(os.path.join(MIDAS_RAIN, "*_qcv-1_*.csv")))
    if not files:
        sys.exit("Raw MIDAS daily rain files not found in %s.\n"
                 "Fetch them first with scripts/download_midas_station_polite.py (needs a CEDA token)." % MIDAS_RAIN)
    tot, cnt = {}, {}
    for fp in files:
        with open(fp, encoding="utf-8") as f:
            lines = f.readlines()
        di = next(i for i, l in enumerate(lines) if l.strip() == "data")
        hdr = [h.strip() for h in lines[di + 1].strip().split(",")]
        for l in lines[di + 2:]:
            if l.strip() in ("", "end data"):
                continue
            p = [x.strip() for x in l.strip().split(",")]
            if len(p) != len(hdr):
                continue
            r = dict(zip(hdr, p))
            if r.get("version_num") != "1" or r.get("prcp_amt", "") in ("", "NA"):
                continue
            dt = datetime.strptime(r["ob_date"][:10], "%Y-%m-%d") - timedelta(days=1)
            k = (dt.year, dt.month)
            tot[k] = tot.get(k, 0.0) + float(r["prcp_amt"])
            cnt[k] = cnt.get(k, 0) + 1
    return tot, cnt


def monthly_ref(path):
    """Met Office monthly text tables: year, 12 monthly values, annual value (column 14)."""
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            p = line.split()
            if len(p) >= 14 and p[0].isdigit():
                out[int(p[0])] = [float(x) for x in p[1:14]]
    return out


def build():
    vic = {int(r["year"]): r for r in read_csv(os.path.join(D, "marlborough_college_1865_1883_annual.csv"))}
    mwr_m = read_csv(os.path.join(D, "mwr_marlborough_1884_1885_monthly.csv"))
    mwr_a = {int(r["year"]): r for r in read_csv(os.path.join(D, "mwr_marlborough_1905_1920_annual.csv"))}
    # MIDAS annual temperature = mean of the 12 monthly means, each month needing >= 24 daily values
    midas_t = {}
    by_year = {}
    for r in read_csv(os.path.join(D, "midas_marlborough_monthly_1875_1996.csv")):
        by_year.setdefault(int(r["year"]), {})[int(r["month_num"])] = r
    for yr, ms in by_year.items():
        if len(ms) == 12 and all(num(ms[m]["mean_temp_c"]) is not None and int(ms[m]["temp_days"] or 0) >= 24
                                 for m in range(1, 13)):
            midas_t[yr] = sum(num(ms[m]["mean_temp_c"]) for m in range(1, 13)) / 12.0
    wan = {int(r["year"]): num(r["rain_mm_std"]) for r in read_csv(os.path.join(D, "wanham_annual_totals_1966_1978.csv"))}
    rr_mc = parse_rr("MARLBOROUGH-COLLEGE__MARLBOROUGH-COLLEGE.csv")
    rr_mh = parse_rr("MARLBOROUGH-MILDENHALL__MARLBOROUGH-MILDENHALL.csv")
    mtot, mcnt = midas_daily_rain()
    # three proven MIDAS defects replaced from the Ten-Year Sheets
    mtot[(1932, 8)] = rr_mc[1932][8]
    mtot[(1951, 6)] = rr_mc[1951][6]
    for m in range(1, 13):
        mtot[(1960, m)] = rr_mc[1960][m]
    midas_r = {}
    for yr in range(1921, 1994):
        if all((yr, m) in mtot and (mcnt.get((yr, m), 0) >= 25 or yr == 1960) for m in range(1, 13)):
            midas_r[yr] = round(sum(mtot[(yr, m)] for m in range(1, 13)), 1)
    cet = {y: v[12] for y, v in monthly_ref(os.path.join(REF, "hadcet_monthly.txt")).items() if all(x > -90 for x in v[:12])}
    sep = {y: v[12] for y, v in monthly_ref(os.path.join(REF, "HadSEEP_monthly_totals.txt")).items() if all(x >= 0 for x in v[:12])}
    lyn = {}
    for r in read_csv(os.path.join(REF, "lyneham_monthly_1960_2026.csv")):
        lyn.setdefault(int(r["year"]), {})[int(r["month_num"])] = (num(r["mean_temp_c"]), num(r["rainfall_mm"]))

    rows = []
    for yr in range(1865, 1994):
        t_raw = t_84 = t_pre = None
        t_src = r_src = ""
        r_val = None
        if yr <= 1883:
            v = num(vic[yr]["tmean_adopted_c"])
            if v is not None:
                t_raw = t_84 = t_pre = v
                t_src = "Marlborough College NHS (1865-1883, Adopted Mean)"
            r_val = num(vic[yr]["rain_mm"])
            r_src = "Marlborough College NHS (1865-1883)"
        elif yr in (1884, 1885):
            ms = [r for r in mwr_m if int(r["year"]) == yr]
            t_raw = round(sum(float(r["tmean_c"]) for r in ms) / 12.0, 2)
            t_84 = t_pre = round(t_raw - GLAISHER_REDUCTION_C, 2)
            t_src = "Met Office MWR (1884-1885 Table II, Glaisher-reduced)"
            r_val = round(sum(float(r["rain_mm"]) for r in ms), 1)
            r_src = "Met Office MWR (1884-1885 Table II)"
        else:
            if yr in midas_t:
                t_raw = t_84 = round(midas_t[yr], 2)
                t_pre = round(t_raw - PRE1984_STEP_C, 2) if yr >= 1984 else t_raw
                t_src = "Marlborough College (CEDA MIDAS 00891)"
            elif yr in mwr_a:
                t_raw = t_84 = t_pre = num(mwr_a[yr]["tmean_c"])
                t_src = "Marlborough College (Met Office MWR Annual Summary)"
            if yr == 1886:
                r_val = round(sum(rr_mc[1886][m] for m in range(3, 13)) + (rr_mh[1886][1] + rr_mh[1886][2]) * MILDENHALL_RATIO, 1)
                r_src = "Rainfall Rescue College (10 mo) + Mildenhall calib (Jan-Feb)"
            elif yr == 1900:
                r_val = round(sum(rr_mc[1900][m] for m in range(1, 13) if m != 2) + rr_mh[1900][2] * MILDENHALL_RATIO, 1)
                r_src = "Rainfall Rescue College (11 mo) + Mildenhall calib (Feb)"
            elif yr <= 1920:
                r_val = round(sum(rr_mc[yr].values()), 1)
                r_src = "Marlborough College (Met Office Ten-Year Sheet / Rainfall Rescue)"
            elif yr in midas_r:
                r_val = midas_r[yr]
                r_src = ("Marlborough College (MIDAS 00891, Ten-Year Sheet bug-corrected)"
                         if yr in (1932, 1951, 1960) else "Marlborough College (CEDA MIDAS 00891)")
            elif wan.get(yr) is not None:
                r_val = wan[yr]
                r_src = "Marlborough College (WANHM; MIDAS incomplete)"
            elif yr in rr_mc and len(rr_mc[yr]) == 12:
                r_val = round(sum(rr_mc[yr].values()), 1)
                r_src = "Marlborough College (Met Office Ten-Year Sheet / Rainfall Rescue)"
        ly = lyn.get(yr, {})
        ly_t = ly_r = None
        if len(ly) == 12 and all(v[0] is not None for v in ly.values()):
            ly_t = round(sum(v[0] for v in ly.values()) / 12.0, 2)
        if len(ly) == 12 and all(v[1] is not None for v in ly.values()):
            ly_r = round(sum(v[1] for v in ly.values()), 1)
        rows.append({
            "year": yr, "temp_source": t_src, "mean_temp_c_raw": t_raw,
            "mean_temp_c_hom_college_1984": t_84, "mean_temp_c_hom_college_pre1984": t_pre,
            "rain_source": r_src if r_val is not None else "", "rain_mm_raw": r_val,
            "rain_mm_college_equiv": r_val,
            "hadcet_c": round(cet[yr], 2) if yr in cet else None,
            "hadseep_mm": round(sep[yr], 1) if yr in sep else None,
            "lyneham_c": ly_t, "lyneham_rain_mm": ly_r, "notes": NOTES.get(yr, ""),
        })
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(D, "marlborough_college_1865_1993_annual.csv"))
    ap.add_argument("--check", action="store_true", help="compare with the existing file instead of writing")
    a = ap.parse_args()
    rows = build()
    if a.check:
        ref = {int(r["year"]): r for r in read_csv(a.out)}
        exact_bad = tol = 0
        for r in rows:
            for k in FIELDS:
                mine = "" if r[k] is None else str(r[k])
                theirs = ref[r["year"]][k]
                if mine == theirs:
                    continue
                if k.startswith("mean_temp_c") and mine and theirs and abs(float(mine) - float(theirs)) <= 0.021:
                    tol += 1
                    print("within 0.02 C:", r["year"], k, mine, "vs published", theirs)
                else:
                    exact_bad += 1
                    print("DIFF", r["year"], k, repr(mine), "vs", repr(theirs))
        print("rows: %d  exact differences: %d  temperature differences within 0.02 C: %d" % (len(rows), exact_bad, tol))
        print("(1950, 1957 and 1976 differ slightly: the published values were first computed from unrounded "
              "daily-derived monthly means; see METHODS.md)")
        sys.exit(1 if exact_bad else 0)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if v is None else v) for k, v in r.items()})
    print("wrote", a.out, len(rows), "rows")


if __name__ == "__main__":
    main()
