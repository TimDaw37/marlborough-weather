#!/usr/bin/env python3
"""
First-look UHI comparison: Marlborough College vs nearby rural MIDAS Open stations.

Builds an annual CSV of Tmax, Tmin and Tmean for each station, the mean of the
rural neighbours, and Marlborough minus that rural mean. Also prints a brief
linear trend of the difference for Tmin and Tmax, and notes obvious steps.

Gemini is expected to do the full analysis; this is only a first look.
"""
from __future__ import annotations

import csv
import math
import os
from collections import defaultdict
from statistics import mean, pstdev

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJ_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(PROJ_DIR, "data")

# Flagged military/open sites needed for long overlap; villages are the
# unambiguously rural set.
STATIONS = [
    {"id": "00891", "folder": "00891_marlborough", "label": "marlborough", "role": "target"},
    {"id": "00888", "folder": "00888_larkhill", "label": "larkhill", "role": "rural_flagged_military"},
    {"id": "00892", "folder": "00892_porton", "label": "porton", "role": "rural_flagged_military"},
    {"id": "00819", "folder": "00819_lambourn", "label": "lambourn", "role": "rural_village"},
    {"id": "00820", "folder": "00820_letcombe-regis", "label": "letcombe_regis", "role": "rural_village"},
    {"id": "00883", "folder": "00883_lacock", "label": "lacock", "role": "rural_village"},
    {"id": "00852", "folder": "00852_leckford", "label": "leckford", "role": "rural_village"},
]


def parse_badc_csv(path: str):
    text = open(path, encoding="utf-8", errors="replace").read()
    lines = text.splitlines()
    data_idx = None
    for i, ln in enumerate(lines):
        if ln.strip().lower() == "data":
            data_idx = i
            break
    if data_idx is None or data_idx + 1 >= len(lines):
        return []
    header = [h.strip() for h in lines[data_idx + 1].split(",")]
    rows = []
    for ln in lines[data_idx + 2 :]:
        if ln.strip().lower() == "end data":
            break
        if not ln.strip():
            continue
        vals = [v.strip() for v in ln.split(",")]
        if len(vals) >= len(header):
            rows.append(dict(zip(header, vals)))
    return rows


def daily_temps(station_dir: str):
    """Date -> (priority, tmax, tmin), preferring version 1 and 09:00 24h obs."""
    daily = {}
    temp_dir = os.path.join(DATA_DIR, f"midas_{station_dir}", "uk-daily-temperature-obs")
    if not os.path.isdir(temp_dir):
        return daily
    for fn in sorted(os.listdir(temp_dir)):
        if not fn.endswith(".csv"):
            continue
        for r in parse_badc_csv(os.path.join(temp_dir, fn)):
            hc = r.get("ob_hour_count", "")
            if hc not in ("24", ""):
                continue
            dt = r.get("ob_end_time", "")
            if len(dt) < 10:
                continue
            day_key = dt[:10]
            tx = r.get("max_air_temp", "")
            tn = r.get("min_air_temp", "")
            if tx in ("", "NA") or tn in ("", "NA"):
                continue
            try:
                tx_f, tn_f = float(tx), float(tn)
            except ValueError:
                continue
            ver = 1 if r.get("version_num", "") == "1" else 0
            is_09 = 1 if "09:00" in dt else 0
            prio = (ver, is_09)
            if day_key not in daily or prio >= daily[day_key][0]:
                daily[day_key] = (prio, tx_f, tn_f)
    return daily


def annual_from_daily(daily):
    """Annual means only when all 12 months have at least 20 daily obs."""
    monthly = defaultdict(list)
    for day_key, (_, tx, tn) in daily.items():
        yr, mo = int(day_key[:4]), int(day_key[5:7])
        monthly[(yr, mo)].append((tx, tn))
    years = {}
    yr_set = sorted({yr for yr, _ in monthly})
    for yr in yr_set:
        months = []
        for mo in range(1, 13):
            obs = monthly.get((yr, mo), [])
            if len(obs) >= 20:
                tmax = mean(x[0] for x in obs)
                tmin = mean(x[1] for x in obs)
                months.append((tmax, tmin, 0.5 * (tmax + tmin)))
        if len(months) == 12:
            years[yr] = {
                "tmax": round(mean(m[0] for m in months), 3),
                "tmin": round(mean(m[1] for m in months), 3),
                "tmean": round(mean(m[2] for m in months), 3),
            }
    return years


def linreg(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx, my = mean(xs), mean(ys)
    varx = sum((x - mx) ** 2 for x in xs)
    if varx == 0:
        return None
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    slope = cov / varx
    intercept = my - slope * mx
    resid = [y - (intercept + slope * x) for x, y in zip(xs, ys)]
    sse = sum(r ** 2 for r in resid)
    sst = sum((y - my) ** 2 for y in ys)
    r2 = 1 - sse / sst if sst else 0.0
    if n > 2:
        se = math.sqrt(sse / (n - 2) / varx)
    else:
        se = float("nan")
    return {
        "n": n,
        "start": min(xs),
        "end": max(xs),
        "slope_per_year": slope,
        "slope_per_decade": slope * 10,
        "intercept": intercept,
        "r2": r2,
        "se_per_decade": se * 10,
        "mean": my,
    }


def fmt_c(x):
    return f"{x:+.3f}" if x is not None else ""


def block_means(years, values, width=10):
    if not years:
        return []
    out = []
    y0, y1 = min(years), max(years)
    start = (y0 // width) * width
    while start <= y1:
        end = start + width - 1
        chunk = [v for y, v in zip(years, values) if start <= y <= end]
        if chunk:
            out.append((start, end, len(chunk), mean(chunk)))
        start += width
    return out


def biggest_steps(years, values, min_abs=0.25):
    """Year-to-year changes of at least min_abs °C, largest first."""
    steps = []
    for i in range(1, len(years)):
        if years[i] != years[i - 1] + 1:
            continue
        d = values[i] - values[i - 1]
        if abs(d) >= min_abs:
            steps.append((abs(d), years[i - 1], years[i], d))
    steps.sort(reverse=True)
    return steps[:8]


def main():
    series = {}
    for st in STATIONS:
        print(f"Aggregating {st['folder']} ...")
        series[st["label"]] = annual_from_daily(daily_temps(st["folder"]))
        yrs = sorted(series[st["label"]])
        if yrs:
            print(f"  {len(yrs)} complete years, {yrs[0]}-{yrs[-1]}")
        else:
            print("  no complete years")

    rural = [s for s in STATIONS if s["role"].startswith("rural")]
    villages = [s for s in STATIONS if s["role"] == "rural_village"]
    all_years = sorted(set().union(*[set(v) for v in series.values()]))

    rows = []
    for yr in all_years:
        row = {"year": yr}
        for st in STATIONS:
            rec = series[st["label"]].get(yr)
            for k in ("tmax", "tmin", "tmean"):
                row[f"{st['label']}_{k}"] = rec[k] if rec else ""
        for group_name, group in (("rural", rural), ("villages", villages)):
            present = []
            for st in group:
                rec = series[st["label"]].get(yr)
                if rec:
                    present.append(rec)
            row[f"n_{group_name}"] = len(present)
            if present:
                for k in ("tmax", "tmin", "tmean"):
                    row[f"{group_name}_mean_{k}"] = round(mean(r[k] for r in present), 3)
            else:
                for k in ("tmax", "tmin", "tmean"):
                    row[f"{group_name}_mean_{k}"] = ""
            mb = series["marlborough"].get(yr)
            if mb and present:
                for k in ("tmax", "tmin", "tmean"):
                    row[f"marlborough_minus_{group_name}_{k}"] = round(
                        mb[k] - row[f"{group_name}_mean_{k}"], 3
                    )
            else:
                for k in ("tmax", "tmin", "tmean"):
                    row[f"marlborough_minus_{group_name}_{k}"] = ""
        rows.append(row)

    fieldnames = ["year"]
    for st in STATIONS:
        for k in ("tmax", "tmin", "tmean"):
            fieldnames.append(f"{st['label']}_{k}")
    for group_name in ("rural", "villages"):
        fieldnames.append(f"n_{group_name}")
        for k in ("tmax", "tmin", "tmean"):
            fieldnames.append(f"{group_name}_mean_{k}")
        for k in ("tmax", "tmin", "tmean"):
            fieldnames.append(f"marlborough_minus_{group_name}_{k}")

    out_path = os.path.join(DATA_DIR, "midas_marlborough_rural_neighbour_annual.csv")
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    print(f"\nWrote {out_path} ({len(rows)} years)")

    def trend_block(title, key):
        ys, vs = [], []
        for row in rows:
            val = row.get(key, "")
            if val != "":
                ys.append(row["year"])
                vs.append(float(val))
        print(f"\n{title}")
        if len(ys) < 3:
            print("  not enough overlapping years")
            return
        fit = linreg(ys, vs)
        print(
            f"  {fit['start']}-{fit['end']}, n={fit['n']} complete years: "
            f"mean difference {fit['mean']:+.3f} °C, "
            f"linear trend {fit['slope_per_decade']:+.3f} °C/decade "
            f"(SE {fit['se_per_decade']:.3f}, r²={fit['r2']:.2f})"
        )
        print("  10-year block means of the difference:")
        for a, b, n, mu in block_means(ys, vs, 10):
            print(f"    {a}-{b} (n={n}): {mu:+.3f} °C")
        steps = biggest_steps(ys, vs, 0.30)
        if steps:
            print("  largest year-to-year jumps (≥0.30 °C, consecutive years only):")
            for _, y_a, y_b, d in steps:
                print(f"    {y_a} to {y_b}: {d:+.3f} °C")
        else:
            print("  no consecutive-year jump ≥0.30 °C")

    print("\n======== First look: Marlborough minus rural-neighbour mean ========")
    print("Rural-neighbour mean uses all six comparators in years they are complete.")
    print("Larkhill and Porton are flagged military/open sites (needed for pre-1960 overlap).")
    trend_block("Tmax (all six rural neighbours)", "marlborough_minus_rural_tmax")
    trend_block("Tmin (all six rural neighbours)", "marlborough_minus_rural_tmin")
    print("\nVillages only (Lambourn, Letcombe Regis, Lacock, Leckford):")
    trend_block("Tmax (villages only)", "marlborough_minus_villages_tmax")
    trend_block("Tmin (villages only)", "marlborough_minus_villages_tmin")


if __name__ == "__main__":
    main()
