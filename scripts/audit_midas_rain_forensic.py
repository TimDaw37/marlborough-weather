import os, glob, csv
from datetime import datetime, timedelta

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RR_DIR = os.path.join(BASE, 'data', 'reference', 'rainfall_rescue')
MIDAS_DIR = os.path.join(BASE, 'data', 'midas_00891_marlborough')

print("MIDAS_DIR contents:", os.listdir(MIDAS_DIR))
rain_files = sorted(glob.glob(os.path.join(MIDAS_DIR, '**', '*rain*.csv'), recursive=True))
print(f"Found {len(rain_files)} rain files. Sample:", os.path.basename(rain_files[0]), "...", os.path.basename(rain_files[-1]))

# Parse MC Rainfall Rescue
MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December']
with open(os.path.join(RR_DIR, 'MARLBOROUGH-COLLEGE__MARLBOROUGH-COLLEGE.csv'), newline='', encoding='utf-8-sig') as f:
    rows = list(csv.reader(f))
yr_cols = {ci: int(c.strip()) for ci, c in enumerate(rows[4]) if c.strip().isdigit()}
mc = {yr: {} for yr in yr_cols.values()}
for r in rows[5:17]:
    mi = MONTHS.index(r[0].strip()) + 1
    for ci, yr in yr_cols.items():
        if ci < len(r) and r[ci].strip():
            mc[yr][mi] = float(r[ci].strip())

def load_midas_rain_year(yr):
    matches = [f for f in rain_files if f.endswith(f'_{yr}.csv')]
    if not matches: return None, None, None
    fp = matches[0]
    with open(fp, encoding='utf-8') as f:
        lines = f.readlines()
    meta = {}
    for l in lines[:45]:
        p = [x.strip() for x in l.strip().split(',')]
        if len(p) >= 2 and p[0] in ('src_id', 'station_name', 'historic_county_name', 'height', 'location', 'dataset_version', 'met_domain_name', 'observation_station'):
            meta[p[0]] = ','.join(p[1:])
    data_idx = next(i for i, l in enumerate(lines) if l.strip() == 'data')
    header = [h.strip() for h in lines[data_idx+1].strip().split(',')]
    out = []
    for l in lines[data_idx+2:]:
        if l.strip() in ('', 'end data'): continue
        parts = [p.strip() for p in l.strip().split(',')]
        if len(parts) == len(header):
            out.append(dict(zip(header, parts)))
    return os.path.basename(fp), meta, out

# Test raw ob_date vs ob_date-1day on 1922, 1923, 1951, 1959, 1960
for test_yr in [1922, 1951, 1959, 1960]:
    fn, meta, rows = load_midas_rain_year(test_yr)
    print(f"\n=== {test_yr} ({fn}) ===")
    print("  Meta:", meta)
    # Check ob_end_time vs ob_date column names
    print("  Cols:", list(rows[0].keys()) if rows else [])
    if rows:
        print("  First 3 rows:", [(r.get('ob_date'), r.get('ob_end_time'), r.get('version_num'), r.get('met_domain_name'), r.get('ob_day_cnt'), r.get('prcp_amt'), r.get('prcp_amt_q')) for r in rows[:3]])
    # Aggregate v1 by ob_date month vs (ob_date - 1 day) month
    # Wait: in MIDAS daily-rain, ob_date IS the day rain fell (09:00 on ob_date to 09:00 next day) OR the reading date? Let's check!
    by_m_same = {}
    by_m_prev = {}
    for r in rows:
        if r.get('version_num') != '1': continue
        amt = r.get('prcp_amt', '')
        if amt in ('', 'NA'): continue
        val = float(amt)
        dt_str = r.get('ob_date', '')[:10]
        dt = datetime.strptime(dt_str, '%Y-%m-%d')
        by_m_same[(dt.year, dt.month)] = by_m_same.get((dt.year, dt.month), 0.0) + val
        dtp = dt - timedelta(days=1)
        by_m_prev[(dtp.year, dtp.month)] = by_m_prev.get((dtp.year, dtp.month), 0.0) + val
    for m in range(1, 13):
        s_same = by_m_same.get((test_yr, m), 0.0)
        s_prev = by_m_prev.get((test_yr, m), 0.0)
        rr_in = mc.get(test_yr, {}).get(m, float('nan'))
        rr_mm = rr_in * 25.4
        print(f"  {test_yr}-{m:02d}: same={s_same:6.1f} | prev={s_prev:6.1f} | RR={rr_in:5.2f} in ({rr_mm:6.1f} mm) | diff_same={s_same-rr_mm:+6.1f} | diff_prev={s_prev-rr_mm:+6.1f}")

# Inspect 1951-06 raw rows (BOTH v0 and v1!)
print("\n=== 1951-06 RAW DAILY ROWS (ALL VERSIONS) ===")
_, _, r51 = load_midas_rain_year(1951)
for r in r51:
    if r['ob_date'].startswith('1951-06'):
        print(f"  {r['ob_date']} | v={r['version_num']} | dom={r['met_domain_name']} | cnt={r['ob_day_cnt']} | amt={r['prcp_amt']} | q={r['prcp_amt_q']}")

# Check ALL years 1889-1960 for exact monthly match (both same-day and prev-day) to find EVERY genuine MIDAS bug!
print("\n=== SYSTEMATIC SCAN OF ALL MIDAS RAIN YEARS (1889-1960) vs RAINFALL RESCUE ===")
# Build continuous daily series of v1 across all rain files 1889-1961
all_same = {}
all_prev = {}
all_cnt = {}
for yr in range(1889, 1962):
    fn, meta, rows = load_midas_rain_year(yr)
    if not rows: continue
    for r in rows:
        if r.get('version_num') != '1': continue
        amt = r.get('prcp_amt', '')
        if amt in ('', 'NA'): continue
        val = float(amt)
        dt = datetime.strptime(r['ob_date'][:10], '%Y-%m-%d')
        all_same[(dt.year, dt.month)] = all_same.get((dt.year, dt.month), 0.0) + val
        all_cnt[(dt.year, dt.month)] = all_cnt.get((dt.year, dt.month), 0) + 1
        dtp = dt - timedelta(days=1)
        all_prev[(dtp.year, dtp.month)] = all_prev.get((dtp.year, dtp.month), 0.0) + val

# Compare MAE of same vs prev across 1921-1959 (excluding 1951-06)
err_same, err_prev = [], []
big_errs_same, big_errs_prev = [], []
for yr in range(1889, 1961):
    for m in range(1, 13):
        if (yr, m) in all_same and m in mc.get(yr, {}):
            rr_mm = mc[yr][m] * 25.4
            ds = all_same[(yr, m)] - rr_mm
            dp = all_prev.get((yr, m), 0.0) - rr_mm
            if yr != 1960:
                err_same.append(abs(ds))
                err_prev.append(abs(dp))
            if abs(ds) > 5.0:
                big_errs_same.append((yr, m, all_same[(yr,m)], rr_mm, ds, all_cnt.get((yr,m),0)))
            if abs(dp) > 5.0:
                big_errs_prev.append((yr, m, all_prev.get((yr,m),0.0), rr_mm, dp, all_cnt.get((yr,m),0)))

print(f"1889-1959 (n={len(err_same)} mo): MAE(ob_date) = {sum(err_same)/len(err_same):.2f} mm | MAE(ob_date-1d) = {sum(err_prev)/len(err_prev):.2f} mm")
print(f"Months with |diff| > 5.0 mm: ob_date={len(big_errs_same)} | ob_date-1d={len(big_errs_prev)}")
print("\nListing ALL months with |diff| > 5.0 mm using the BETTER alignment:")
best = big_errs_prev if len(big_errs_prev) < len(big_errs_same) else big_errs_same
label = "ob_date-1d" if len(big_errs_prev) < len(big_errs_same) else "ob_date"
print(f"(Best alignment: {label})")
for yr, m, mi, rr, d, n in best:
    print(f"  {yr}-{m:02d}: MIDAS={mi:6.1f} mm (n={n:2d}) | RR_TYS={rr/25.4:5.2f} in ({rr:6.1f} mm) | diff={d:+7.1f} | ratio={mi/rr if rr>0 else 0:.4f}")
