import os, csv, math

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RR_DIR = os.path.join(BASE, 'data', 'reference', 'rainfall_rescue')
DATA_DIR = os.path.join(BASE, 'data')
MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December']

def parse_rr(fn):
    with open(os.path.join(RR_DIR, fn), newline='', encoding='utf-8-sig') as f:
        rows = list(csv.reader(f))
    yr_cols = {ci: int(c.strip()) for ci, c in enumerate(rows[4]) if c.strip().isdigit()}
    data = {yr: {} for yr in yr_cols.values()}
    for r in rows[5:17]:
        mi = MONTHS.index(r[0].strip()) + 1
        for ci, yr in yr_cols.items():
            if ci < len(r) and r[ci].strip():
                data[yr][mi] = float(r[ci].strip()) * 25.4
    return data

mc = parse_rr('MARLBOROUGH-COLLEGE__MARLBOROUGH-COLLEGE.csv')
mh = parse_rr('MARLBOROUGH-MILDENHALL__MARLBOROUGH-MILDENHALL.csv')

# Also load our visually digitized 1865-1883 Victorian NHS monthly rainfall (covers 1875-1883 where MC RR is blank!)
vic = {}
with open(os.path.join(DATA_DIR, 'marlborough_college_1865_1883_monthly.csv'), newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        if r.get('rain_mm'):
            vic.setdefault(int(r['year']), {})[int(r['month'])] = float(r['rain_mm'])

# Combine MC College direct (1865-1883 from Vic NHS, 1887-1920 from RR) vs Mildenhall (1866-1920)
pairs_mo = []
pairs_ann = []
for yr in range(1866, 1925):
    mc_y = vic.get(yr) if yr <= 1883 else mc.get(yr, {})
    mh_y = mh.get(yr, {})
    if len(mc_y) == 12 and len(mh_y) == 12:
        pairs_ann.append((yr, sum(mc_y.values()), sum(mh_y.values())))
        for m in range(1, 13):
            pairs_mo.append((mc_y[m], mh_y[m]))

# Compute ratio & Pearson r
mc_ann_s = sum(x for _, x, _ in pairs_ann)
mh_ann_s = sum(y for _, _, y in pairs_ann)
ratio = mc_ann_s / mh_ann_s
xs = [x for x, _ in pairs_mo]
ys = [y for _, y in pairs_mo]
mx, my = sum(xs)/len(xs), sum(ys)/len(ys)
r_mo = sum((x-mx)*(y-my) for x,y in pairs_mo) / math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))

xa = [x for _, x, _ in pairs_ann]
ya = [y for _, _, y in pairs_ann]
mxa, mya = sum(xa)/len(xa), sum(ya)/len(ya)
r_ann = sum((x-mxa)*(y-mya) for x,y in zip(xa,ya)) / math.sqrt(sum((x-mxa)**2 for x in xa)*sum((y-mya)**2 for y in ya))

# Annual MAE of scaled Mildenhall vs College
errs = [abs(y*ratio - x) for _, x, y in pairs_ann]
print(f"Marlborough College vs Mildenhall (2.5 km E, 456 ft vs 450 ft) over {len(pairs_ann)} overlapping years (1866-1924):")
print(f"  Monthly r = {r_mo:.4f} (n={len(pairs_mo)} mo) | Annual r = {r_ann:.4f} (n={len(pairs_ann)} yr)")
print(f"  Exact ratio College / Mildenhall = {ratio:.4f} (+{(ratio-1)*100:.2f}%) | Scaled Annual MAE = {sum(errs)/len(errs):.1f} mm")

# Check 1865-1874 Vic NHS vs Rainfall Rescue MC!
print("\nCross-check Vic NHS (visually digitized) vs Rainfall Rescue MC (1865-1874):")
for yr in range(1865, 1875):
    vt = sum(vic[yr].values())
    rt = sum(mc[yr].values())
    print(f"  {yr}: VicNHS={vt:6.1f} mm | RR_MC={rt:6.1f} mm | diff={vt-rt:+5.1f} mm")

# Show exact filled values for 1884, 1885, 1886 (Jan-Feb), 1900 (Feb)
print("\nGap fill values for 1884-1886 and Feb 1900:")
for yr in [1884, 1885]:
    mh_t = sum(mh[yr].values())
    print(f"  {yr}: Mildenhall={mh_t:.1f} mm -> Calibrated College = {mh_t*ratio:.1f} mm")
# 1886: Jan-Feb from calibrated Mildenhall + Mar-Dec direct College!
c86_mar_dec = sum(mc[1886][m] for m in range(3, 13))
mh86_jf = (mh[1886][1] + mh[1886][2]) * ratio
print(f"  1886: College Mar-Dec={c86_mar_dec:.1f} mm + Calib Mildenhall Jan-Feb={mh86_jf:.1f} mm (raw MH JF={mh[1886][1]+mh[1886][2]:.1f}) -> Total = {c86_mar_dec+mh86_jf:.1f} mm (MH full yr calib={sum(mh[1886].values())*ratio:.1f} mm)")
# 1900: 11 months direct College + Feb from calibrated Mildenhall!
c00_11 = sum(mc[1900][m] for m in range(1, 13) if m != 2)
mh00_feb = mh[1900][2] * ratio
print(f"  1900: College 11-mo={c00_11:.1f} mm + Calib Mildenhall Feb={mh00_feb:.1f} mm (raw MH Feb={mh[1900][2]:.1f} mm = {mh[1900][2]/25.4:.2f} in) -> Total = {c00_11+mh00_feb:.1f} mm (MH full yr calib={sum(mh[1900].values())*ratio:.1f} mm)")
