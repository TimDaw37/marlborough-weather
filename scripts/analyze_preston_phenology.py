import os, csv, json, math
from datetime import date

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, 'data')

# Visually verified from reportmarlborou01unkngoog (MCNHS Report No. 18, Christmas 1873, pp. 105-160)
# Format: (num, latin, common, guild, leaf, {year: ('Mon', day, prev6wk_temp_F, prev6wk_rain_in_day, prev6wk_rain_days)})
SPECIES = [
    (110, 'Galanthus nivalis', 'Snowdrop', 'Early spring (Jan–Feb)', 174, {
        1865: (2, 20, 33.0, 0.11, 25),
        1866: (2,  3, 41.7, 0.16, 31),
        1867: (2,  6, 35.2, 0.11, 26),
        1868: (2,  3, 36.7, 0.14, 15),
        1869: (1, 11, 44.6, 0.17, 34),
        1870: (2, 11, 37.1, 0.10, 20),
        1871: (2, 10, 33.4, 0.09, 26),
        1872: (1, 21, 39.9, 0.15, 32),
        1873: (1, 24, 43.4, 0.18, 36),
    }),
    (101, 'Corylus avellana', 'Hazel', 'Early spring (Jan–Feb)', 170, {
        1865: (3, 10, 35.1, 0.08, 26),
        1866: (2, 21, 40.9, 0.15, 29),
        1867: (2, 15, 38.0, 0.13, 29),
        1868: (2, 16, 39.1, 0.15, 19),
        1869: (1, 17, 43.7, 0.16, 31),
        1870: (2, 10, 37.5, 0.10, 21),
        1871: (2, 13, 34.4, 0.09, 27),
        1872: (1, 29, 40.2, 0.21, 34),
        1873: (1, 24, 43.4, 0.18, 36),
    }),
    (3, 'Ranunculus ficaria', 'Lesser Celandine', 'Early spring (Jan–Feb)', 121, {
        1865: (3,  6, 34.6, 0.11, 28),
        1866: (2, 10, 42.2, 0.17, 34),
        1867: (2,  9, 35.1, 0.13, 27),
        1868: (2, 15, 39.0, 0.15, 19),
        1869: (1, 30, 41.2, 0.14, 25),
        1870: (3,  1, 34.0, 0.08, 15),
        1871: (2, 23, 37.2, 0.07, 25),
        1872: (2, 10, 41.2, 0.19, 35),
        1873: (2, 17, 37.4, 0.08, 22),
    }),
    (109, 'Narcissus pseudonarcissus', 'Daffodil', 'Mid spring (Mar)', 174, {
        1865: (4,  3, 36.7, 0.05, 19),
        1866: (3,  6, 38.1, 0.11, 26),
        1867: (2, 22, 39.4, 0.10, 27),
        1868: (2, 24, 40.7, 0.13, 20),
        1869: (2, 12, 43.0, 0.13, 24),
        1870: (3, 25, 36.8, 0.06, 19),
        1871: (3, 10, 41.1, 0.06, 22),
        1872: (2, 26, 42.7, 0.14, 34),
        1873: (3, 10, 35.4, 0.07, 22),
    }),
    (1, 'Anemone nemorosa', 'Wood Anemone', 'Mid spring (Mar)', 120, {
        1865: (4,  6, 37.3, 0.04, 19),
        1866: (3, 18, 37.0, 0.09, 25),
        1867: (3, 11, 41.1, 0.09, 30),
        1868: (3,  2, 40.8, 0.10, 19),
        1869: (2, 27, 42.4, 0.10, 24),
        1870: (3, 20, 36.0, 0.06, 19),
        1871: (3, 12, 42.1, 0.06, 23),
        1872: (2, 29, 42.9, 0.13, 33),
        1873: (3,  9, 35.4, 0.07, 21),
    }),
    (7, 'Caltha palustris', 'Marsh Marigold', 'Mid spring (Mar)', 123, {
        1865: (4, 13, 39.1, 0.03, 13),
        1866: (3, 21, 36.4, 0.08, 23),
        1867: (2, 27, 41.7, 0.10, 30),
        1868: (3, 23, 42.6, 0.07, 26),
        1869: (3,  5, 42.5, 0.11, 28),
        1870: (3, 20, 36.0, 0.06, 19),
        1871: (4,  1, 43.6, 0.04, 13),
        1872: (2, 14, 41.7, 0.17, 35),
        1873: (2, 27, 34.3, 0.07, 19),
    }),
    (93, 'Primula veris', 'Cowslip', 'Mid spring (Mar–Apr)', 166, {
        1865: (4,  7, 37.5, 0.04, 18),
        1866: (4,  5, 38.4, 0.07, 26),
        1867: (3, 30, 37.4, 0.10, 27),
        1868: (4,  5, 42.8, 0.07, 20),
        1869: (3, 20, 40.1, 0.08, 26),
        1870: (4,  3, 38.3, 0.05, 17),
        1871: (3, 26, 43.9, 0.04, 15),
        1872: (3, 19, 44.5, 0.06, 23),
        1873: (3, 26, 37.8, 0.09, 24),
    }),
    (41, 'Prunus spinosa', 'Blackthorn (Sloe)', 'Mid spring (Mar–Apr)', 140, {
        1865: (4, 16, 39.9, 0.02, 13),
        1866: (3, 28, 36.9, 0.06, 22),
        1867: (4,  7, 37.5, 0.10, 26),
        1868: (3, 29, 42.5, 0.08, 25),
        1869: (2, 20, 42.8, 0.10, 22),
        1870: (4, 16, 39.8, 0.03, 10),
        1871: (4,  1, 43.6, 0.04, 13),
        1872: (3, 30, 43.2, 0.08, 22),
        1873: (4, 10, 40.9, 0.08, 26),
    }),
    (13, 'Cardamine pratensis', 'Cuckoo-flower', 'Mid spring (Mar–Apr)', 126, {
        1865: (4, 20, 41.6, 0.04, 16),
        1866: (4, 22, 43.4, 0.08, 27),
        1867: (4, 18, 40.3, 0.12, 28),
        1868: (3, 31, 42.6, 0.07, 23),
        1869: (3, 25, 38.8, 0.06, 22),
        1870: (4, 14, 39.2, 0.05, 16),
        1871: (4,  1, 43.6, 0.04, 13),
        1872: (3, 12, 44.6, 0.07, 27),
        1873: (4, 11, 41.1, 0.08, 25),
    }),
    (111, 'Hyacinthoides non-scripta', 'Bluebell', 'Mid spring (Mar–Apr)', 175, {
        1865: (4, 16, 39.9, 0.02, 13),
        1866: (4, 13, 40.5, 0.09, 25),
        1867: (4,  9, 37.8, 0.10, 26),
        1868: (4,  5, 42.8, 0.07, 20),
        1869: (4,  9, 38.5, 0.05, 22),
        1870: (4, 22, 41.7, 0.03,  6),
        1871: (4, 14, 44.0, 0.05, 14),
        1872: (3, 31, 43.3, 0.08, 22),
        1873: (4, 17, 42.1, 0.07, 22),
    }),
    (26, 'Aesculus hippocastanum', 'Horse Chestnut', 'Late spring (May)', 132, {
        1865: (4, 25, 43.7, 0.04, 13),
        1866: (5,  5, 45.4, 0.07, 26),
        1867: (4, 27, 43.8, 0.11, 31),
        1868: (5,  6, 45.5, 0.06, 13),
        1869: (4, 26, 44.0, 0.06, 21),
        1870: (5, 12, 45.3, 0.03,  6),
        1871: (4, 26, 45.4, 0.07, 13),
        1872: (4, 30, 43.7, 0.09, 20),
        1873: (5,  3, 44.6, 0.04, 18),
    }),
    (25, 'Acer campestre', 'Field Maple', 'Late spring (May)', 132, {
        1865: (4, 24, 43.4, 0.04, 13),
        1866: (5,  6, 45.4, 0.07, 26),
        1867: (4, 28, 44.1, 0.11, 30),
        1868: (5,  6, 45.5, 0.06, 13),
        1869: (4, 22, 42.3, 0.06, 20),
        1870: (5, 12, 45.3, 0.03,  6),
        1871: (4, 30, 46.3, 0.09, 16),
        1872: (5, 14, 45.8, 0.08, 22),
        1873: (5, 15, 45.2, 0.05, 19),
    }),
    (50, 'Crataegus monogyna', 'Hawthorn', 'Late spring (May)', 144, {
        1865: (5,  7, 48.9, 0.04, 16),
        1866: (5, 14, 45.8, 0.08, 25),
        1867: (5,  7, 47.5, 0.07, 24),
        1868: (5,  6, 45.5, 0.06, 13),
        1869: (4, 30, 45.2, 0.04, 17),
        1870: (5, 14, 45.8, 0.04,  8),
        1871: (5,  2, 46.4, 0.09, 16),
        1872: (5,  9, 46.3, 0.08, 22),
        1873: (5, 10, 44.6, 0.06, 20),
    }),
    (49, 'Rosa canina', 'Dog Rose', 'Late spring (May–Jun)', 144, {
        1865: (5, 22, 51.4, 0.08, 22),
        1866: (6,  9, 49.4, 0.06, 15),
        1867: (6,  1, 49.5, 0.08, 21),
        1868: (5, 23, 50.5, 0.09, 18),
        1869: (5, 23, 49.1, 0.10, 21),
        1870: (5, 30, 49.3, 0.05,  9),
        1871: (5, 26, 48.8, 0.09, 17),
        1872: (6,  3, 47.9, 0.09, 27),
        1873: (6, 13, 49.6, 0.06, 20),
    }),
]

# Load visually digitized 1865-1883 Marlborough College monthly temps!
mc_mo = {}
with open(os.path.join(DATA_DIR, 'marlborough_college_1865_1883_monthly.csv'), newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        yr = int(r['year'])
        mo = int(r['month'])
        # Use tmean_adopted_c (Glaisher-reduced Stevenson equivalent!)
        t = r.get('tmean_adopted_c') or r.get('tmean_maxmin_c')
        if t:
            mc_mo[(yr, mo)] = float(t)

# Compute seasonal mean temperatures (C) for 1865-1873
def season_temp(yr, months):
    vals = [mc_mo[(yr, m)] for m in months if (yr, m) in mc_mo]
    return sum(vals) / len(vals)

seasons = {}
for yr in range(1865, 1874):
    seasons[yr] = {
        'JF':   season_temp(yr, [1, 2]),
        'JFM':  season_temp(yr, [1, 2, 3]),
        'FM':   season_temp(yr, [2, 3]),
        'FMA':  season_temp(yr, [2, 3, 4]),
        'MA':   season_temp(yr, [3, 4]),
        'MAM':  season_temp(yr, [3, 4, 5]),
        'AM':   season_temp(yr, [4, 5]),
    }

print("=== 1865-1873 MARLBOROUGH COLLEGE SPRING TEMPERATURES (Adopted Mean, °C) ===")
for yr in range(1865, 1874):
    s = seasons[yr]
    print(f"  {yr}: JF={s['JF']:5.2f} | JFM={s['JFM']:5.2f} | FMA={s['FMA']:5.2f} | MAM={s['MAM']:5.2f}")

def ols(xs, ys):
    n = len(xs)
    mx = sum(xs)/n
    my = sum(ys)/n
    sxx = sum((x-mx)**2 for x in xs)
    syy = sum((y-my)**2 for y in ys)
    sxy = sum((x-mx)*(y-my) for x,y in zip(xs, ys))
    slope = sxy / sxx
    intercept = my - slope * mx
    r = sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else 0.0
    # two-tailed t-stat (df = n-2 = 7)
    t_stat = r * math.sqrt((n - 2) / max(1e-12, 1 - r*r))
    return slope, intercept, r, t_stat

# Save flat CSV & compute summary stats
rows_out = []
summary_out = []
print("\n=== PRESTON 1865-1873 PHENOLOGY SENSITIVITY (DAYS PER +1°C) ===")
print(f"{'Species':22s} | {'Mean DOY':8s} | {'Range':5s} | {'Best Win':8s} | {'Slope (d/°C)':12s} | {'r':7s} | {'t(df=7)':7s} | {'6wk r':6s}")

# Also build composite Early-Mid Spring Index (10 species flowering Jan-Apr!)
early_mid_doy = {yr: [] for yr in range(1865, 1874)}
all14_doy = {yr: [] for yr in range(1865, 1874)}

for num, latin, common, guild, leaf, yr_map in SPECIES:
    doys = []
    t6s = []
    for yr in range(1865, 1874):
        m, d, t6f, r6, rd6 = yr_map[yr]
        # Standard non-leap DOY convention or exact calendar DOY
        doy = (date(yr, m, d) - date(yr, 1, 1)).days + 1
        doys.append(doy)
        t6c = (t6f - 32.0) * 5.0 / 9.0
        t6s.append(t6c)
        all14_doy[yr].append(doy)
        if num in (110, 101, 3, 109, 1, 7, 93, 41, 13, 111):
            early_mid_doy[yr].append(doy)
        rows_out.append({
            'preston_num': num,
            'latin_name': latin,
            'common_name': common,
            'guild': guild,
            'source_leaf': leaf,
            'year': yr,
            'month': m,
            'day': d,
            'doy': doy,
            'preston_prev6wk_temp_f': t6f,
            'preston_prev6wk_temp_c': round(t6c, 2),
            'preston_prev6wk_rain_in_day': r6,
            'preston_prev6wk_rain_days': rd6,
            'mc_jf_c': round(seasons[yr]['JF'], 2),
            'mc_jfm_c': round(seasons[yr]['JFM'], 2),
            'mc_fma_c': round(seasons[yr]['FMA'], 2),
            'mc_mam_c': round(seasons[yr]['MAM'], 2),
        })
    mean_doy = sum(doys) / len(doys)
    rng = max(doys) - min(doys)
    # Pick biologically matched temperature window
    if mean_doy < 55:
        win = 'JF'
    elif mean_doy < 85:
        win = 'JFM'
    elif mean_doy < 110:
        win = 'FMA'
    else:
        win = 'MAM'
    xs = [seasons[yr][win] for yr in range(1865, 1874)]
    slope, intercept, r, t_stat = ols(xs, doys)
    _, _, r6, _ = ols(t6s, doys)
    print(f"{common:22s} | {mean_doy:8.1f} | {rng:3d} d | {win:8s} | {slope:+8.2f} d/°C | {r:+7.3f} | {t_stat:+7.2f} | {r6:+6.3f}")
    summary_out.append({
        'preston_num': num, 'latin_name': latin, 'common_name': common, 'guild': guild,
        'mean_doy': round(mean_doy, 1), 'min_doy': min(doys), 'max_doy': max(doys), 'range_days': rng,
        'temp_window': win, 'slope_days_per_c': round(slope, 2), 'r': round(r, 3), 't_stat_df7': round(t_stat, 2),
        'prev6wk_r': round(r6, 3),
    })

# Composite 10-species Early/Mid-Spring Phenology Index vs JFM and FMA
comp10 = [sum(early_mid_doy[yr])/len(early_mid_doy[yr]) for yr in range(1865, 1874)]
jfm_xs = [seasons[yr]['JFM'] for yr in range(1865, 1874)]
fma_xs = [seasons[yr]['FMA'] for yr in range(1865, 1874)]
s_jfm, _, r_jfm, t_jfm = ols(jfm_xs, comp10)
s_fma, _, r_fma, t_fma = ols(fma_xs, comp10)
print(f"\nCOMPOSITE 10-SPECIES SPRING INDEX (Jan–Apr flora) vs JFM Temp: slope = {s_jfm:+.2f} days/°C, r = {r_jfm:+.4f}, t(7) = {t_jfm:+.2f}")
print(f"COMPOSITE 10-SPECIES SPRING INDEX (Jan–Apr flora) vs FMA Temp: slope = {s_fma:+.2f} days/°C, r = {r_fma:+.4f}, t(7) = {t_fma:+.2f}")
for yr, val, tj in zip(range(1865, 1874), comp10, jfm_xs):
    print(f"  {yr}: Composite DOY = {val:5.1f} | JFM = {tj:5.2f}°C")

# Write CSV & JSON
csv_path = os.path.join(DATA_DIR, 'preston_phenology_1865_1873.csv')
with open(csv_path, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()))
    w.writeheader()
    w.writerows(rows_out)

json_path = os.path.join(DATA_DIR, 'preston_phenology_summary.json')
with open(json_path, 'w', encoding='utf-8') as f:
    json.dump({
        'source': 'Rev. T. A. Preston, Report of the Marlborough College Natural History Society, No. 18 (Christmas 1873), pp. 96-160 (reportmarlborou01unkngoog)',
        'species_count': len(SPECIES),
        'years': list(range(1865, 1874)),
        'composite_10sp_vs_jfm': {'slope_days_per_c': round(s_jfm, 2), 'r': round(r_jfm, 4), 't_stat_df7': round(t_jfm, 2)},
        'composite_10sp_vs_fma': {'slope_days_per_c': round(s_fma, 2), 'r': round(r_fma, 4), 't_stat_df7': round(t_fma, 2)},
        'composite_annual': [{'year': yr, 'composite10_doy': round(v, 2), 'jfm_c': round(seasons[yr]['JFM'], 2), 'fma_c': round(seasons[yr]['FMA'], 2)} for yr, v in zip(range(1865, 1874), comp10)],
        'species_summary': summary_out,
    }, f, indent=2)

print(f"\nSaved {csv_path} ({len(rows_out)} rows) and {json_path}")
