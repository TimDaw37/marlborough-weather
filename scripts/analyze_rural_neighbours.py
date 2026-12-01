import os, glob, csv, json, math
from datetime import datetime, timedelta
from collections import defaultdict
import numpy as np
from scipy import stats

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, 'data')

STATIONS = [
    ("00891", "00891_marlborough",    "Marlborough College", "target"),
    ("00888", "00888_larkhill",       "Larkhill",            "downland_military"),
    ("00892", "00892_porton",         "Porton",              "downland_military"),
    ("00819", "00819_lambourn",       "Lambourn",            "rural_village"),
    ("00820", "00820_letcombe-regis", "Letcombe Regis",      "rural_village"),
    ("00883", "00883_lacock",         "Lacock",              "rural_village"),
    ("00852", "00852_leckford",       "Leckford",            "rural_village"),
]

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * R * math.asin(math.sqrt(a))

def parse_badc(path):
    lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    meta = {}
    idx = None
    for i, l in enumerate(lines):
        if l.strip().lower() == "data":
            idx = i
            break
        p = [x.strip() for x in l.split(",")]
        if len(p) >= 3 and p[0] in ("observation_station", "historic_county_name", "location", "height", "midas_station_id"):
            meta[p[0]] = ",".join(p[2:])
    if idx is None: return meta, []
    hdr = [h.strip() for h in lines[idx+1].split(",")]
    rows = []
    for l in lines[idx+2:]:
        if l.strip().lower() == "end data": break
        if not l.strip(): continue
        vals = [v.strip() for v in l.split(",")]
        if len(vals) >= len(hdr):
            rows.append(dict(zip(hdr, vals)))
    return meta, rows

# 1. Load monthly Tmax, Tmin, Tmean & Rain (ob_date-1d!) for all 7 MIDAS stations
st_meta = {}
st_mo_t = {} # label -> {(yr, mo): (tx, tn, tm)}
st_mo_r = {} # label -> {(yr, mo): (sum_mm, n_days, max_day)}

for sid, folder, name, role in STATIONS:
    # Temp
    d_tx, d_tn = {}, {}
    meta_got = {}
    t_files = sorted(glob.glob(os.path.join(DATA_DIR, f"midas_{folder}", "uk-daily-temperature-obs", "*.csv")))
    for fp in t_files:
        m, rows = parse_badc(fp)
        if not meta_got and m: meta_got = m
        for r in rows:
            if r.get("ob_hour_count", "") not in ("24", ""): continue
            dt = r.get("ob_end_time", "")
            if len(dt) < 10: continue
            day = dt[:10]
            prio = (1 if r.get("version_num", "") == "1" else 0, 1 if "09:00" in dt else 0)
            for col, tgt in (("max_air_temp", d_tx), ("min_air_temp", d_tn)):
                v = r.get(col, "")
                if v not in ("", "NA"):
                    try:
                        vf = float(v)
                        if day not in tgt or prio >= tgt[day][0]:
                            tgt[day] = (prio, vf)
                    except ValueError: pass
    mo_tx, mo_tn = defaultdict(list), defaultdict(list)
    for d, (_, v) in d_tx.items(): mo_tx[(int(d[:4]), int(d[5:7]))].append(v)
    for d, (_, v) in d_tn.items(): mo_tn[(int(d[:4]), int(d[5:7]))].append(v)
    st_mo_t[name] = {}
    for ym in sorted(set(mo_tx) & set(mo_tn)):
        if len(mo_tx[ym]) >= 22 and len(mo_tn[ym]) >= 22:
            tx, tn = float(np.mean(mo_tx[ym])), float(np.mean(mo_tn[ym]))
            st_mo_t[name][ym] = (tx, tn, 0.5*(tx+tn))

    # Rain (ob_date - 1d!)
    d_r = {}
    r_files = sorted(glob.glob(os.path.join(DATA_DIR, f"midas_{folder}", "uk-daily-rain-obs", "*.csv")))
    for fp in r_files:
        m, rows = parse_badc(fp)
        if not meta_got and m: meta_got = m
        for r in rows:
            dt = r.get("ob_date", "")
            if len(dt) < 10: continue
            rday = (datetime.strptime(dt[:10], "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
            v = r.get("prcp_amt", "")
            if v in ("", "NA"): continue
            try: vf = float(v)
            except ValueError: continue
            dc = int(r["ob_day_cnt"]) if r.get("ob_day_cnt", "").isdigit() else 1
            prio = (1 if r.get("version_num", "") == "1" else 0, 1 if dc == 1 else 0)
            if rday not in d_r or prio >= d_r[rday][0]:
                d_r[rday] = (prio, vf, dc)
    mo_rv, mo_rc = defaultdict(list), defaultdict(int)
    for d, (_, v, dc) in d_r.items():
        ym = (int(d[:4]), int(d[5:7]))
        mo_rv[ym].append(v); mo_rc[ym] += dc
    st_mo_r[name] = {}
    for ym, vals in mo_rv.items():
        if mo_rc[ym] >= 26:
            st_mo_r[name][ym] = (sum(vals), mo_rc[ym], max(vals))

    loc = meta_got.get("location", "0,0").split(",")
    lat, lon = float(loc[0]), float(loc[1]) if len(loc) > 1 else 0.0
    elev = meta_got.get("height", "").split(",")[0]
    st_meta[name] = {"id": sid, "county": meta_got.get("historic_county_name", ""), "lat": lat, "lon": lon, "elev_m": elev, "role": role}

mc_lat, mc_lon = st_meta["Marlborough College"]["lat"], st_meta["Marlborough College"]["lon"]
print("=== 1. STATION METADATA & COVERAGE ===")
for sid, folder, name, role in STATIONS:
    m = st_meta[name]
    dist = haversine_km(mc_lat, mc_lon, m["lat"], m["lon"])
    m["dist_km"] = round(dist, 1)
    yrs_t = sorted({y for y, mo in st_mo_t[name] if all((y, k) in st_mo_t[name] for k in range(1,13))})
    yrs_r = sorted({y for y, mo in st_mo_r[name] if all((y, k) in st_mo_r[name] for k in range(1,13))})
    print(f"  {sid} {name:20s} ({m['county']:10s}) | elev={m['elev_m']:>3s}m | dist={dist:4.1f} km | T:{len(yrs_t):2d} yrs ({yrs_t[0] if yrs_t else '-'}-{yrs_t[-1] if yrs_t else '-'}) | R:{len(yrs_r):2d} yrs")

# Annual temp dict
st_ann_t = {}
for _, _, name, _ in STATIONS:
    st_ann_t[name] = {}
    for yr in range(1920, 1997):
        if all((yr, m) in st_mo_t[name] for m in range(1, 13)):
            tx = float(np.mean([st_mo_t[name][(yr, m)][0] for m in range(1,13)]))
            tn = float(np.mean([st_mo_t[name][(yr, m)][1] for m in range(1,13)]))
            st_ann_t[name][yr] = (tx, tn, 0.5*(tx+tn), tx - tn) # Tmax, Tmin, Tmean, DTR

# Also load RAF Lyneham 12-mo annual for cross-check
lyn_mo = defaultdict(list)
for r in csv.DictReader(open(os.path.join(DATA_DIR, "reference", "lyneham_monthly_1960_2026.csv"), encoding="utf-8")):
    if r["mean_temp_c"]:
        lyn_mo[int(r["year"])].append((float(r["avg_max_c"]) if r.get("avg_max_c") else np.nan, float(r["avg_min_c"]) if r.get("avg_min_c") else np.nan, float(r["mean_temp_c"])))
lyn_ann = {y: (float(np.nanmean([x[0] for x in v])), float(np.nanmean([x[1] for x in v])), float(np.mean([x[2] for x in v]))) for y, v in lyn_mo.items() if len(v) == 12}

# 2. SNHT (Alexandersson 1986) changepoint test helper
def snht(yrs, vals):
    y = np.array(vals, dtype=float)
    n = len(y)
    if n < 10: return None
    std = np.std(y, ddof=1)
    if std < 1e-9: return None
    z = (y - np.mean(y)) / std
    best_t, best_k = -1.0, -1
    for k in range(3, n - 3):
        z1 = np.mean(z[:k])
        z2 = np.mean(z[k:])
        tk = k * z1**2 + (n - k) * z2**2
        if tk > best_t:
            best_t, best_k = tk, k
    step = float(np.mean(y[best_k:]) - np.mean(y[:best_k]))
    return {"T_max": round(float(best_t), 2), "break_yr": int(yrs[best_k]), "prev_yr": int(yrs[best_k-1]), "step_c": round(step, 3)}

# 3. PAIRWISE INDIVIDUAL-STATION ANALYSIS (MARLBOROUGH minus EACH RURAL STATION)
print("\n=== 2. PAIRWISE DIFFERENCES: MARLBOROUGH COLLEGE minus EACH RURAL NEIGHBOUR ===")
pairwise_res = {}
for _, _, name, role in STATIONS[1:]:
    yrs = sorted(set(st_ann_t["Marlborough College"]) & set(st_ann_t[name]))
    if len(yrs) < 5: continue
    dtx = [st_ann_t["Marlborough College"][y][0] - st_ann_t[name][y][0] for y in yrs]
    dtn = [st_ann_t["Marlborough College"][y][1] - st_ann_t[name][y][1] for y in yrs]
    dtm = [st_ann_t["Marlborough College"][y][2] - st_ann_t[name][y][2] for y in yrs]
    ddtr = [st_ann_t["Marlborough College"][y][3] - st_ann_t[name][y][3] for y in yrs]
    s_tx = stats.linregress(yrs, dtx)
    s_tn = stats.linregress(yrs, dtn)
    s_tm = stats.linregress(yrs, dtm)
    s_dtr = stats.linregress(yrs, ddtr)
    cp_tm = snht(yrs, dtm)
    cp_tx = snht(yrs, dtx)
    cp_tn = snht(yrs, dtn)
    print(f"\n  vs {name} ({yrs[0]}-{yrs[-1]}, n={len(yrs)} yr, {st_meta[name]['dist_km']} km, elev {st_meta[name]['elev_m']}m):")
    print(f"    Mean diffs: Tmax={np.mean(dtx):+.3f}°C | Tmin={np.mean(dtn):+.3f}°C | Tmean={np.mean(dtm):+.3f}°C | DTR={np.mean(ddtr):+.3f}°C")
    print(f"    Trends/dec: Tmax={s_tx.slope*10:+.3f} (p={s_tx.pvalue:.3f}) | Tmin={s_tn.slope*10:+.3f} (p={s_tn.pvalue:.3f}) | Tmean={s_tm.slope*10:+.3f} (p={s_tm.pvalue:.3f}) | DTR={s_dtr.slope*10:+.3f}")
    print(f"    SNHT max:   Tmean T={cp_tm['T_max']} at {cp_tm['break_yr']} ({cp_tm['step_c']:+.3f}°C) | Tmax T={cp_tx['T_max']} at {cp_tx['break_yr']} ({cp_tx['step_c']:+.3f}°C) | Tmin T={cp_tn['T_max']} at {cp_tn['break_yr']} ({cp_tn['step_c']:+.3f}°C)")
    pairwise_res[name] = {
        "n": len(yrs), "span": f"{yrs[0]}-{yrs[-1]}",
        "mean_dtx": round(float(np.mean(dtx)), 3), "mean_dtn": round(float(np.mean(dtn)), 3), "mean_dtm": round(float(np.mean(dtm)), 3),
        "slope_dtx_dec": round(float(s_tx.slope*10), 3), "p_dtx": round(float(s_tx.pvalue), 4),
        "slope_dtn_dec": round(float(s_tn.slope*10), 3), "p_dtn": round(float(s_tn.pvalue), 4),
        "slope_dtm_dec": round(float(s_tm.slope*10), 3), "p_dtm": round(float(s_tm.pvalue), 4),
        "snht_tmean": cp_tm, "snht_tmax": cp_tx, "snht_tmin": cp_tn,
    }

# 4. COMPOSITION-BIAS-FREE FIXED-EFFECTS RURAL COMPOSITE (1921-1996)!
# Anchor Larkhill = 0, then compute exact pairwise mean offset of every other rural station relative to Larkhill (or Leckford bridge for Lambourn!)
# Better: least-squares fixed effects! For every station i and year t: Y_{i,t} = alpha_i + mu_t + eps
# With sum(alpha_i) = 0 (or anchored to Larkhill's datum), solves exact station offsets & year means with ZERO composition jumps!
print("\n=== 3. COMPOSITION-BIAS-FREE FIXED-EFFECTS RURAL COMPOSITE (1921-1996) ===")
rural_names = [name for _, _, name, _ in STATIONS[1:]]

def solve_fixed_effects(var_idx):
    # var_idx: 0=Tmax, 1=Tmin, 2=Tmean, 3=DTR
    obs = []
    for i, name in enumerate(rural_names):
        for yr, tup in st_ann_t[name].items():
            obs.append((i, yr, tup[var_idx]))
    yrs_all = sorted({yr for _, yr, _ in obs})
    yr_to_j = {yr: j for j, yr in enumerate(yrs_all)}
    S = len(rural_names)
    T = len(yrs_all)
    # Parameter vector: alpha_1..alpha_{S-1} (with alpha_0 = 0 for Larkhill), followed by mu_0..mu_{T-1}
    A = np.zeros((len(obs), (S - 1) + T))
    b = np.zeros(len(obs))
    for k, (i, yr, val) in enumerate(obs):
        if i > 0:
            A[k, i - 1] = 1.0
        A[k, (S - 1) + yr_to_j[yr]] = 1.0
        b[k] = val
    sol, _, _, _ = np.linalg.lstsq(A, b, rcond=None)
    alphas = {rural_names[0]: 0.0}
    for i in range(1, S):
        alphas[rural_names[i]] = float(sol[i - 1])
    # Center alphas so mean over all 6 rural stations is 0
    a_mean = float(np.mean(list(alphas.values())))
    alphas = {k: v - a_mean for k, v in alphas.items()}
    mus = {yrs_all[j]: float(sol[(S - 1) + j] + a_mean) for j in range(T)}
    return alphas, mus

fe_alphas, fe_mus = {}, {}
for idx, vname in enumerate(("Tmax", "Tmin", "Tmean", "DTR")):
    fe_alphas[vname], fe_mus[vname] = solve_fixed_effects(idx)
print("  Solved Fixed-Effects Station Offsets (relative to 6-station Rural Mean):")
for name in rural_names:
    print(f"    {name:16s} ({st_meta[name]['elev_m']:>3s}m): Tmax={fe_alphas['Tmax'][name]:+.3f} | Tmin={fe_alphas['Tmin'][name]:+.3f} | Tmean={fe_alphas['Tmean'][name]:+.3f}")

# Compute Marlborough − Fixed-Effects Rural Composite across 1921-1993!
fe_yrs = sorted(set(st_ann_t["Marlborough College"]) & set(fe_mus["Tmean"]))
fe_d = {}
for idx, vname in enumerate(("Tmax", "Tmin", "Tmean", "DTR")):
    fe_d[vname] = [st_ann_t["Marlborough College"][y][idx] - fe_mus[vname][y] for y in fe_yrs]

print(f"\n  Marlborough College minus Composition-Free Rural Composite (1921-1993, n={len(fe_yrs)} yr):")
fe_summary = {}
for span_lbl, y1, y2 in [
    ("Full 1921-1993",      1921, 1993),
    ("Pre-1990 1921-1988",  1921, 1988),
    ("Modern 1959-1993",    1959, 1993),
    ("Modern 1959-1988",    1959, 1988),
]:
    idxs = [i for i, y in enumerate(fe_yrs) if y1 <= y <= y2]
    ys_sub = [fe_yrs[i] for i in idxs]
    print(f"    {span_lbl:20s} (n={len(idxs):2d}):")
    fe_summary[span_lbl] = {}
    for vname in ("Tmax", "Tmin", "Tmean", "DTR"):
        vs = [fe_d[vname][i] for i in idxs]
        lr = stats.linregress(ys_sub, vs)
        cp = snht(ys_sub, vs)
        print(f"      Δ{vname:5s}: mean={np.mean(vs):+.3f}°C | trend={lr.slope*10:+.3f}°C/dec (p={lr.pvalue:.4f}) | SNHT T={cp['T_max']} at {cp['break_yr']} ({cp['step_c']:+.3f}°C)")
        fe_summary[span_lbl][vname] = {"mean": round(float(np.mean(vs)),3), "slope_dec": round(float(lr.slope*10),3), "p": round(float(lr.pvalue),4), "snht": cp}

# 5. 1966-1996 ERA DIAGNOSTIC: MARLBOROUGH COLLEGE vs RURAL COMPOSITE vs RAF LYNEHAM
print("\n=== 4. 1984 & 1990-1993 SHIFTS: COLLEGE vs RURAL COMPOSITE vs LYNEHAM ===")
for lbl, y1, y2 in [
    ("1921-1939", 1921, 1939),
    ("1940-1954", 1940, 1954),
    ("1955-1965", 1955, 1965),
    ("1966-1978 (WANHM)", 1966, 1978),
    ("1979-1983 (Post-WANHM)", 1979, 1983),
    ("1984-1988 (College+WR E1)", 1984, 1988),
    ("1990-1993 (College late)", 1990, 1993),
]:
    ys = [y for y in fe_yrs if y1 <= y <= y2]
    if not ys: continue
    mc_r_tm = np.mean([st_ann_t["Marlborough College"][y][2] - fe_mus["Tmean"][y] for y in ys])
    mc_r_tx = np.mean([st_ann_t["Marlborough College"][y][0] - fe_mus["Tmax"][y] for y in ys])
    mc_r_tn = np.mean([st_ann_t["Marlborough College"][y][1] - fe_mus["Tmin"][y] for y in ys])
    # Also Lyneham - Rural Composite!
    ly_ys = [y for y in range(y1, y2+1) if y in lyn_ann and y in fe_mus["Tmean"]]
    ly_r_tm = np.mean([lyn_ann[y][2] - fe_mus["Tmean"][y] for y in ly_ys]) if ly_ys else float('nan')
    print(f"  {lbl:26s}: MC−Rural={mc_r_tm:+.3f} (Tx {mc_r_tx:+.3f}, Tn {mc_r_tn:+.3f}) | Lyn−Rural={ly_r_tm:+.3f}")

# 6. SEASONAL UHI CHECK (JJA Tmin vs DJF Tmin on Fixed-Effects Rural Composite!)
print("\n=== 5. SEASONAL UHI CHECK (MARLBOROUGH minus LARKHILL 1921-1980 & VILLAGES 1959-1993) ===")
for s_lbl, mos in [("DJF Winter", [12,1,2]), ("MAM Spring", [3,4,5]), ("JJA Summer", [6,7,8]), ("SON Autumn", [9,10,11])]:
    # vs Larkhill 1921-1980
    yrs_l, dtx_l, dtn_l = [], [], []
    for y in range(1921, 1981):
        if all((y, m) in st_mo_t["Marlborough College"] and (y, m) in st_mo_t["Larkhill"] for m in mos):
            yrs_l.append(y)
            dtx_l.append(np.mean([st_mo_t["Marlborough College"][(y,m)][0] - st_mo_t["Larkhill"][(y,m)][0] for m in mos]))
            dtn_l.append(np.mean([st_mo_t["Marlborough College"][(y,m)][1] - st_mo_t["Larkhill"][(y,m)][1] for m in mos]))
    lr_tx = stats.linregress(yrs_l, dtx_l)
    lr_tn = stats.linregress(yrs_l, dtn_l)
    print(f"  {s_lbl} vs Larkhill (1921-80, n={len(yrs_l)}): ΔTmax mean={np.mean(dtx_l):+.2f} ({lr_tx.slope*10:+.3f}/dec, p={lr_tx.pvalue:.3f}) | ΔTmin mean={np.mean(dtn_l):+.2f} ({lr_tn.slope*10:+.3f}/dec, p={lr_tn.pvalue:.3f})")

# 7. BONUS FORENSIC RAINFALL BUG CHECK ACROSS ALL 6 RURAL NEIGHBOURS (1960, 1932-08, AND ANY 0.0 / 1/2.54 MONTHS!)
print("\n=== 6. CHECKING ALL 6 RURAL MIDAS NEIGHBOURS FOR 1960 / 1932-08 / ZERO-FILL RAIN BUGS ===")
for _, _, name, _ in STATIONS[1:]:
    # Check 1960 annual total
    r60 = [st_mo_r[name][(1960, m)][0] for m in range(1,13) if (1960, m) in st_mo_r[name]]
    s60 = f"{sum(r60):.1f} mm ({len(r60)}/12 mo)" if r60 else "no 1960 data"
    # Check 1932-08
    r32 = st_mo_r[name].get((1932, 8))
    s32 = f"{r32[0]:.1f} mm (max {r32[2]:.1f})" if r32 else "no 1932-08"
    # Check 1951-06
    r51 = st_mo_r[name].get((1951, 6))
    s51 = f"{r51[0]:.1f} mm (max {r51[2]:.1f})" if r51 else "no 1951-06"
    # Check ANY 0.0 mm months across entire record!
    zeros = [ym for ym, (tot, cnt, mx) in sorted(st_mo_r[name].items()) if tot == 0.0 and cnt >= 28]
    # Check ANY suspiciously low annual rain (<480 mm)
    low_yrs = []
    for y in range(1920, 1997):
        ms = [st_mo_r[name][(y, m)][0] for m in range(1,13) if (y, m) in st_mo_r[name]]
        if len(ms) == 12 and sum(ms) < 480:
            low_yrs.append((y, round(sum(ms), 1)))
    print(f"  {name:16s}: 1960={s60:20s} | 1932-08={s32:18s} | 1951-06={s51:18s} | 0.0mm mos={zeros} | yrs<480mm={low_yrs}")

# Save full JSON + fixed-effects composite CSV for charting
out_csv = os.path.join(DATA_DIR, "midas_marlborough_fixed_effects_rural_1921_1996.csv")
with open(out_csv, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["year","mc_tmax","mc_tmin","mc_tmean","rural_fe_tmax","rural_fe_tmin","rural_fe_tmean","mc_minus_rural_tmax","mc_minus_rural_tmin","mc_minus_rural_tmean","mc_minus_rural_dtr","lyneham_tmean"])
    for y in range(1921, 1997):
        mc = st_ann_t["Marlborough College"].get(y)
        rtx, rtn, rtm, rdtr = fe_mus["Tmax"].get(y), fe_mus["Tmin"].get(y), fe_mus["Tmean"].get(y), fe_mus["DTR"].get(y)
        ly = lyn_ann.get(y)
        w.writerow([
            y,
            round(mc[0],3) if mc else "", round(mc[1],3) if mc else "", round(mc[2],3) if mc else "",
            round(rtx,3) if rtx is not None else "", round(rtn,3) if rtn is not None else "", round(rtm,3) if rtm is not None else "",
            round(mc[0]-rtx,3) if (mc and rtx is not None) else "",
            round(mc[1]-rtn,3) if (mc and rtn is not None) else "",
            round(mc[2]-rtm,3) if (mc and rtm is not None) else "",
            round(mc[3]-rdtr,3) if (mc and rdtr is not None) else "",
            round(ly[2],3) if ly else "",
        ])

out_json = os.path.join(DATA_DIR, "midas_rural_neighbours_audit.json")
with open(out_json, "w", encoding="utf-8") as f:
    json.dump({"stations": st_meta, "pairwise": pairwise_res, "fixed_effects_offsets": fe_alphas, "fixed_effects_summary": fe_summary}, f, indent=2)
print(f"\nSaved {out_csv} and {out_json}")
