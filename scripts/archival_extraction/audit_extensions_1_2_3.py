import os, csv, json, re, math

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RR_DIR = os.path.join(BASE, 'data', 'reference', 'rainfall_rescue')
MIDAS_DIR = os.path.join(BASE, 'data', 'midas_00891_marlborough')
DATA_DIR = os.path.join(BASE, 'data')

MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December']

def parse_rr(path):
    with open(path, newline='', encoding='utf-8-sig') as f:
        rows = list(csv.reader(f))
    # Find row with years
    yr_row_idx = None
    for i, r in enumerate(rows):
        if sum(1 for c in r if c.strip().isdigit() and 1800 <= int(c.strip()) <= 2000) >= 3:
            yr_row_idx = i
            break
    if yr_row_idx is None:
        return {}, {}
    yr_cols = {}
    for ci, c in enumerate(rows[yr_row_idx]):
        if c.strip().isdigit() and 1800 <= int(c.strip()) <= 2000:
            yr_cols[ci] = int(c.strip())
    data = {yr: {} for yr in yr_cols.values()}
    totals = {}
    for r in rows[yr_row_idx+1:]:
        if not r: continue
        lbl = r[0].strip()
        if lbl in MONTHS:
            mi = MONTHS.index(lbl) + 1
            for ci, yr in yr_cols.items():
                if ci < len(r) and r[ci].strip() not in ('', 'NA', 'nan'):
                    try:
                        data[yr][mi] = float(r[ci].strip())
                    except:
                        pass
        elif lbl.lower() == 'total':
            for ci, yr in yr_cols.items():
                if ci < len(r) and r[ci].strip() not in ('', 'NA', 'nan'):
                    try:
                        totals[yr] = float(r[ci].strip())
                    except:
                        pass
    return data, totals

mc, mc_tot = parse_rr(os.path.join(RR_DIR, 'MARLBOROUGH-COLLEGE__MARLBOROUGH-COLLEGE.csv'))
mc2, _ = parse_rr(os.path.join(RR_DIR, 'MARLBOROUGH-COLLEGE__MARLBOROUGH-COLLEGE-2.csv'))
mc3, _ = parse_rr(os.path.join(RR_DIR, 'MARLBOROUGH-COLLEGE__MARLBOROUGH-COLLEGE-3.csv'))
mh, mh_tot = parse_rr(os.path.join(RR_DIR, 'MARLBOROUGH-MILDENHALL__MARLBOROUGH-MILDENHALL.csv'))

print("=== 1. RAINFALL RESCUE COVERAGE ===")
print("MC-2 years with data:", {y: len(d) for y, d in mc2.items() if d})
print("MC-3 years with data:", {y: len(d) for y, d in mc3.items() if d})
print("MC (main) incomplete/missing years 1865-1960:")
for yr in range(1865, 1961):
    d = mc.get(yr, {})
    if len(d) != 12:
        miss = [m for m in range(1,13) if m not in d]
        print(f"  {yr}: MC={len(d):2d}/12 (missing {miss}) | MH={len(mh.get(yr,{})):2d}/12 | MC_tot={mc_tot.get(yr)}")

# Also check TYRain 1880-1889 and 1900-1909 directly!
for fn in ['MARLBOROUGH-COLLEGE__TYRain_1880-1889_05_pt2-page-069.csv', 'MARLBOROUGH-COLLEGE__TYRain_1900-1909_10_pt1-page-110.csv']:
    print(f"\nRaw {fn}:")
    with open(os.path.join(RR_DIR, fn), encoding='utf-8-sig') as f:
        for l in f.readlines()[:18]:
            print(" ", l.strip())

# 2. FULL AUDIT OF MIDAS MONTHLY RAIN (1875-1960) vs RAINFALL RESCUE (MC)
print("\n=== 2. FULL MIDAS RAIN AUDIT vs RAINFALL RESCUE (1875-1960) ===")
with open(os.path.join(DATA_DIR, 'midas_marlborough_monthly_1875_1996.csv'), newline='', encoding='utf-8') as f:
    rd = csv.DictReader(f)
    print("MIDAS monthly cols:", rd.fieldnames)
    midas_mo = {}
    for r in rd:
        yr = int(r['year'])
        mo = int(r['month_num'] if 'month_num' in r else r['month'])
        val = r.get('rainfall_mm', '')
        if val != '':
            midas_mo[(yr, mo)] = (float(val), int(r.get('rain_days_obs', 0) or 0))

anomalies = []
diffs = []
n_matched = 0
for yr in range(1875, 1961):
    for mo in range(1, 13):
        if (yr, mo) in midas_mo and mo in mc.get(yr, {}):
            mi_v, mi_n = midas_mo[(yr, mo)]
            rr_in = mc[yr][mo]
            rr_mm = rr_in * 25.4
            diff = mi_v - rr_mm
            ratio = (mi_v / rr_mm) if rr_mm > 1.0 else (1.0 if mi_v < 1.0 else 999.0)
            n_matched += 1
            diffs.append(abs(diff))
            if abs(diff) > 8.0 or (rr_mm > 5.0 and (ratio < 0.8 or ratio > 1.2)):
                anomalies.append((yr, mo, mi_v, mi_n, rr_in, rr_mm, diff, ratio))

diffs.sort()
print(f"Matched MIDAS vs RR months (1875-1960): {n_matched}")
print(f"Median abs diff: {diffs[len(diffs)//2]:.2f} mm | P90: {diffs[int(len(diffs)*0.9)]:.2f} mm | P95: {diffs[int(len(diffs)*0.95)]:.2f} mm")
print(f"Anomalous months (|diff|>8mm or ratio outside 0.8..1.2): {len(anomalies)}")
for yr, mo, mi_v, mi_n, rr_in, rr_mm, diff, ratio in anomalies:
    print(f"  {yr}-{mo:02d}: MIDAS={mi_v:6.1f} mm (n={mi_n:2d}) | RR={rr_in:5.2f} in ({rr_mm:6.1f} mm) | diff={diff:+7.1f} | ratio={ratio:.4f}")

# 3. INSPECT RAW DAILY MIDAS ROWS FOR ANY ANOMALOUS MONTHS (esp 1951-06, 1960, and any others found!)
print("\n=== 3. RAW DAILY MIDAS INSPECTION (1951-06 & 1960 & OTHER ANOMALIES) ===")
def inspect_midas_rain_file(yr, target_mo=None):
    fp = os.path.join(MIDAS_DIR, f'midas-open_uk-daily-rain-obs_dv-202607_wiltshire_00891_marlborough_qcv-1_{yr}.csv')
    if not os.path.exists(fp):
        print(f"  Missing file: {fp}")
        return
    with open(fp, encoding='utf-8') as f:
        lines = f.readlines()
    meta = {}
    for l in lines[:40]:
        if ',' in l:
            p = [x.strip() for x in l.strip().split(',')]
            if p[0] in ('src_id', 'station_name', 'historic_county_name', 'height', 'location', 'dataset_version'):
                meta[p[0]] = ','.join(p[1:])
    data_idx = next(i for i, l in enumerate(lines) if l.strip() == 'data')
    header = [h.strip() for h in lines[data_idx+1].strip().split(',')]
    rows = []
    for l in lines[data_idx+2:]:
        if l.strip() in ('', 'end data'):
            continue
        parts = [p.strip() for p in l.strip().split(',')]
        if len(parts) == len(header):
            rows.append(dict(zip(header, parts)))
    if target_mo is not None:
        mrows = [r for r in rows if r['ob_date'].startswith(f'{yr}-{target_mo:02d}')]
        v1 = [r for r in mrows if r['version_num'] == '1']
        v0 = [r for r in mrows if r['version_num'] == '0']
        print(f"  {yr}-{target_mo:02d} (meta={meta}): total={len(mrows)} rows (v1={len(v1)}, v0={len(v0)})")
        for r in v1[:10]:
            print(f"    v1 {r['ob_date']} | dom={r['met_domain_name']} | cnt={r['ob_day_cnt']} | amt={r['prcp_amt']} | q={r['prcp_amt_q']}")
        if v1:
            print(f"    v1 unique amt: {sorted(set(r['prcp_amt'] for r in v1))[:10]} | unique q: {sorted(set(r['prcp_amt_q'] for r in v1))}")
        if v0:
            print(f"    v0 unique amt: {sorted(set(r['prcp_amt'] for r in v0))[:10]} | unique q: {sorted(set(r['prcp_amt_q'] for r in v0))}")
    else:
        print(f"  {yr} FULL YEAR (meta={meta}): total rows={len(rows)}")
        by_m = {}
        for r in rows:
            if r['version_num'] != '1': continue
            m = int(r['ob_date'][5:7])
            by_m.setdefault(m, []).append(r)
        v0_rows = [r for r in rows if r['version_num'] == '0']
        print(f"  v0 row count: {len(v0_rows)}, v1 row count: {sum(len(v) for v in by_m.values())}")
        tot_mi = 0.0
        tot_rr_in = 0.0
        for m in range(1, 13):
            mr = by_m.get(m, [])
            vals = [float(r['prcp_amt']) for r in mr if r['prcp_amt'] not in ('', 'NA')]
            qs = sorted(set(r['prcp_amt_q'] for r in mr))
            doms = sorted(set(r['met_domain_name'] for r in mr))
            s = sum(vals)
            tot_mi += s
            rr_in = mc.get(yr, {}).get(m, float('nan'))
            tot_rr_in += rr_in
            rr_mm = rr_in * 25.4
            print(f"    {yr}-{m:02d}: n={len(vals):2d}, MIDAS={s:5.1f} mm (x2.54={s*2.54:5.1f}), max_day={max(vals) if vals else 0:4.1f}, RR_TYS={rr_in:5.2f} in ({rr_mm:5.1f} mm), ratio={s/rr_mm:.4f}, q={qs}, dom={doms}")
        print(f"    TOTAL: MIDAS={tot_mi:.1f} mm (x2.54={tot_mi*2.54:.1f} mm) | RR_TYS={tot_rr_in:.2f} in ({tot_rr_in*25.4:.1f} mm) | ratio={tot_mi/(tot_rr_in*25.4):.4f}")

inspect_midas_rain_file(1951, 6)
inspect_midas_rain_file(1960, None)
# Also inspect non-1960 anomalies if any!
for yr, mo, *_ in anomalies:
    if yr not in (1951, 1960):
        inspect_midas_rain_file(yr, mo)
