#!/usr/bin/env python3
"""Draw figure 11: the 1994 HadUK-Grid splice against HadCET, and flowering-date warming.

Panels 1 and 2 are drawn from the repository series:
  data/marlborough_master_1865_2025_annual.csv
  data/marlborough_maxmin_annual_1865_2025.csv
  data/haduk_grid_marlborough_1km_monthly_1961_2025.csv
  data/reference/hadcet_monthly.txt
Panel 3 uses the verified flowering-date figures in data/modern_data_audit.json.

Writes charts/fig11_splice_and_phenology_audit.png
Usage: python scripts/plot_fig11_splice_and_phenology_audit.py
"""
from __future__ import annotations

import csv
import json
import os
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
CHARTS = os.path.join(BASE, "charts")
os.makedirs(CHARTS, exist_ok=True)

NAVY = "#1b4965"
RED = "#c0392b"
GREY = "#8a9199"
GREEN = "#2d6a4f"
BLACK = "#222222"
ORANGE = "#d35400"
BLUE = "#1d4ed8"
SLATE = "#64748b"
PINK = "#fde8e8"
AMBER = "#f4e4c4"


def parse_hadcet(path):
    out = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            parts = line.split()
            if len(parts) >= 14 and re.match(r"^\d{4}$", parts[0]) and float(parts[13]) > -90:
                out[int(parts[0])] = float(parts[13])
    return out


def centred_mean(years, values, half=5, min_n=8):
    lookup = {y: v for y, v in zip(years, values) if v is not None}
    xs, ys = [], []
    for y in years:
        window = [lookup[k] for k in range(y - half, y + half + 1) if k in lookup]
        if len(window) >= min_n:
            xs.append(y)
            ys.append(sum(window) / len(window))
    return xs, ys


def load_master():
    rows = list(csv.DictReader(open(os.path.join(DATA, "marlborough_master_1865_2025_annual.csv"), encoding="utf-8")))
    years, raw, pre = [], [], []
    for r in rows:
        years.append(int(r["year"]))
        raw.append(float(r["mean_temp_c_raw"]) if r["mean_temp_c_raw"] else None)
        pre.append(float(r["mean_temp_c_hom_college_pre1984"]) if r["mean_temp_c_hom_college_pre1984"] else None)
    return years, raw, pre


def load_haduk_annual():
    buckets = {}
    path = os.path.join(DATA, "haduk_grid_marlborough_1km_monthly_1961_2025.csv")
    with open(path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            y = int(r["year"])
            buckets.setdefault(y, []).append((float(r["tasmax_c"]) + float(r["tasmin_c"])) / 2)
    return {y: sum(v) / 12 for y, v in buckets.items() if len(v) == 12}


def load_maxmin():
    rows = list(csv.DictReader(open(os.path.join(DATA, "marlborough_maxmin_annual_1865_2025.csv"), encoding="utf-8")))
    out = {k: [] for k in ("year", "tmax", "tmin", "dtr", "cet_tmax", "cet_tmin", "cet_dtr")}
    for r in rows:
        y = int(r["year"])
        if not (r["tmax_c"] and r["tmin_c"] and r["hadcet_tmax_c"] and r["hadcet_tmin_c"]):
            continue
        tx, tn = float(r["tmax_c"]), float(r["tmin_c"])
        cx, cn = float(r["hadcet_tmax_c"]), float(r["hadcet_tmin_c"])
        out["year"].append(y)
        out["tmax"].append(tx - cx)
        out["tmin"].append(tn - cn)
        out["dtr"].append((tx - tn) - (cx - cn))
        out["cet_tmax"].append(cx)
        out["cet_tmin"].append(cn)
        out["cet_dtr"].append(cx - cn)
    return out


def style_ax(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, ls=":", alpha=0.45)
    ax.tick_params(labelsize=9.2)


def draw():
    audit = json.load(open(os.path.join(DATA, "modern_data_audit.json"), encoding="utf-8"))
    years, raw, pre = load_master()
    haduk = load_haduk_annual()
    cet = parse_hadcet(os.path.join(DATA, "reference", "hadcet_monthly.txt"))
    mm = load_maxmin()

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.labelsize": 9.5,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    })

    fig = plt.figure(figsize=(14.2, 17.2))
    gs = fig.add_gridspec(3, 1, height_ratios=[1.18, 1.08, 1.28], hspace=0.40,
                          left=0.08, right=0.97, top=0.905, bottom=0.05)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1])
    ax3 = fig.add_subplot(gs[2])
    # Panel 3 needs a wide left margin for the study labels; panels 1 and 2 do not.
    pos3 = ax3.get_position()
    ax3.set_position([0.27, pos3.y0, 0.97 - 0.27, pos3.height])

    fig.suptitle("1994–2025 HadUK-Grid Splice & Flowering-Date Audit",
                 fontsize=15.5, fontweight="bold", y=0.978)
    fig.text(0.08, 0.948,
             "College thermometers to 1993; Met Office HadUK-Grid 1 km cell from 1994.  "
             "Audit 28 December 2026.  HadCET is the Met Office Central England series.",
             fontsize=9.2, color="#333333")

    # ----- panel 1 -----
    style_ax(ax1)
    ax1.axvspan(1993.5, 2026.2, color=PINK, zorder=0)
    ax1.axvspan(1989.5, 1993.5, color=AMBER, alpha=0.55, zorder=0)
    college_y = [y for y, v in zip(years, raw) if v is not None and y <= 1993]
    college_v = [v for y, v in zip(years, raw) if v is not None and y <= 1993]
    modern_y = [y for y, v in zip(years, raw) if v is not None and y >= 1994]
    modern_v = [v for y, v in zip(years, raw) if v is not None and y >= 1994]
    ax1.plot(college_y, college_v, color=NAVY, lw=0.7, alpha=0.55, zorder=2)
    ax1.scatter(college_y, college_v, s=14, color=NAVY, zorder=3)
    ax1.plot(modern_y, modern_v, color=RED, lw=0.7, alpha=0.55, zorder=2)
    ax1.scatter(modern_y, modern_v, s=14, color=RED, zorder=3)
    cell_y = [y for y in range(1921, 1994) if y in haduk]
    ax1.plot(cell_y, [haduk[y] for y in cell_y], color=GREY, lw=1.0, alpha=0.85, zorder=1)
    pre_y = [y for y, v in zip(years, pre) if v is not None and y >= 1984]
    pre_v = [v for y, v in zip(years, pre) if v is not None and y >= 1984]
    ax1.plot(pre_y, pre_v, color=GREEN, lw=1.15, ls="--", zorder=2)
    spliced_y = [y for y, v in zip(years, raw) if v is not None]
    spliced_v = [v for v in raw if v is not None]
    mx, my = centred_mean(spliced_y, spliced_v)
    ax1.plot(mx, my, color=BLACK, lw=2.0, zorder=4)
    ax1.axvline(1993.5, color="#666666", lw=0.9, ls=":")
    ax1.set_xlim(1863, 2027)
    ax1.set_ylim(7.25, 12.45)
    ax1.set_ylabel("Annual mean temperature (°C)")
    ax1.set_title("1   Annual mean temperature: College record to 1993, HadUK-Grid from 1994", loc="left", pad=8)
    ax1.text(1994.4, 12.18, "HadUK-Grid era", color=RED, fontsize=8, ha="left")
    ax1.text(1993.5, 7.38, "splice 1993/94", color="#555555", fontsize=7.6, ha="center")
    ax1.annotate("1984 step", xy=(1984, 9.35), xytext=(1968.5, 7.55),
                 fontsize=7.6, color=NAVY, ha="center",
                 arrowprops=dict(arrowstyle="-", color=NAVY, lw=0.6))
    ax1.annotate("1990–93 Tmax step", xy=(1991.5, 9.55), xytext=(2004.5, 7.55),
                 fontsize=7.6, color="#8a5a00", ha="left",
                 arrowprops=dict(arrowstyle="-", color="#8a5a00", lw=0.6))
    handles1 = [
        Line2D([0], [0], color=NAVY, marker="o", lw=0.8, ms=4, label="Marlborough College, as measured (to 1993)"),
        Line2D([0], [0], color=RED, marker="o", lw=0.8, ms=4, label="HadUK-Grid 1 km cell, adjusted to College (1994–2025)"),
        Line2D([0], [0], color=GREY, lw=1.2, label="HadUK-Grid 1 km cell, unadjusted (1921–93)"),
        Line2D([0], [0], color=GREEN, lw=1.2, ls="--", label="Alternative: pre-1984 site datum"),
        Line2D([0], [0], color=BLACK, lw=2.0, label="11-year centred mean, spliced series"),
    ]
    ax1.legend(handles=handles1, loc="upper left", frameon=False, fontsize=8.0, ncol=2)

    # ----- panel 2 -----
    style_ax(ax2)
    ax2.axvspan(1993.5, 2026.2, color=PINK, zorder=0)
    ax2.axhline(0, color="#bbbbbb", lw=0.7)
    series = (
        ("tmax", ORANGE, "Tmax minus HadCET Tmax"),
        ("tmin", BLUE, "Tmin minus HadCET Tmin"),
        ("dtr", SLATE, "DTR minus HadCET DTR"),
    )
    for key, colour, _lab in series:
        ax2.plot(mm["year"], mm[key], color=colour, lw=0.7, alpha=0.45)
        ax2.scatter(mm["year"], mm[key], s=11, color=colour, zorder=3)
        sx, sy = centred_mean(mm["year"], mm[key])
        ax2.plot(sx, sy, color=colour, lw=2.0, zorder=4)
    ax2.axvline(1984, color=NAVY, lw=0.8, ls=":")
    ax2.axvline(1993.5, color="#666666", lw=0.9, ls=":")
    ax2.set_xlim(1918, 2027)
    ax2.set_ylim(-2.25, 2.75)
    ax2.set_ylabel("Marlborough minus HadCET (°C)")
    ax2.set_xlabel("Year")
    ax2.set_title("2   Days, nights and daily range vs HadCET: steps inside the College record, not at the 1994 join", loc="left", pad=10)
    ax2.text(1994.4, 2.52, "HadUK-Grid era", color=RED, fontsize=8)
    ax2.legend(handles=[
        Line2D([0], [0], color=ORANGE, marker="o", lw=1.6, ms=4, label="Tmax minus HadCET Tmax"),
        Line2D([0], [0], color=BLUE, marker="o", lw=1.6, ms=4, label="Tmin minus HadCET Tmin"),
        Line2D([0], [0], color=SLATE, marker="o", lw=1.6, ms=4, label="DTR minus HadCET DTR"),
    ], loc="lower right", frameon=False, fontsize=8.2, ncol=3)

    # ----- panel 3 -----
    style_ax(ax3)
    ph = audit["phenology"]
    labels = [
        "JNCC UK Spring Index\n1998–2025 vs 1891–1947\n11.4 days earlier",
        "Fitter & Fitter 2002, Chinnor\n1991–2000 vs 1954–1990\n4.5 days earlier, 385 species",
        "Büntgen et al. 2022, UK\n1987–2019 vs earlier\n26 days earlier (17 d for 25\ncontinuously recorded species)",
        "Marlborough hawthorn and\nhorse-chestnut, iNaturalist\n2016–2026 vs 1865–1908; 14–17 days earlier",
    ]
    y = np.arange(len(ph))[::-1]
    bar_h = 0.32
    for i, row in enumerate(ph):
        yi = y[i]
        obs = row["observed_spring_warming_c"]
        lo, hi = row["implied_warming_c"]
        mid = 0.5 * (lo + hi)
        ax3.barh(yi + bar_h / 2, obs, height=bar_h, color=NAVY, zorder=3)
        ax3.barh(yi - bar_h / 2, mid, height=bar_h, color="#e08a2c", zorder=3)
        ax3.plot([lo, hi], [yi - bar_h / 2, yi - bar_h / 2], color="#333333", lw=1.3, zorder=4)
        ax3.plot([lo, lo], [yi - bar_h / 2 - 0.08, yi - bar_h / 2 + 0.08], color="#333333", lw=1.3, zorder=4)
        ax3.plot([hi, hi], [yi - bar_h / 2 - 0.08, yi - bar_h / 2 + 0.08], color="#333333", lw=1.3, zorder=4)
        ax3.text(obs + 0.08, yi + bar_h / 2, f"{obs:.2f} °C", va="center", ha="left", fontsize=8.6, color=NAVY)
        implied = f"{lo:.1f}–{hi:.1f} °C"
        ax3.text(hi + 0.08, yi - bar_h / 2, implied, va="center", ha="left", fontsize=8.6, color="#9a4d00")
    ax3.set_yticks(y)
    ax3.set_yticklabels(labels, fontsize=8.6)
    ax3.set_xlim(0, 6.55)
    ax3.set_ylim(-0.7, 3.7)
    ax3.set_xlabel("Spring warming (°C). Blue: observed in the Marlborough series. Orange: implied by flowering-date advance (whisker = sensitivity range)")
    ax3.set_title("3   Flowering dates as an independent check on the modern warming", loc="left", pad=10)
    ax3.legend(handles=[
        Patch(facecolor=NAVY, label="Observed spring warming, Marlborough series (College + HadUK-Grid)"),
        Patch(facecolor="#e08a2c", label="Warming implied by flowering-date advance"),
    ], loc="upper right", frameon=False, fontsize=8.2)
    ax3.grid(True, axis="x", ls=":", alpha=0.45)
    ax3.grid(False, axis="y")

    out = os.path.join(CHARTS, "fig11_splice_and_phenology_audit.png")
    fig.savefig(out, dpi=170, facecolor="white")
    plt.close(fig)
    print("wrote", out)
    docs_charts = os.path.join(BASE, "docs", "charts")
    os.makedirs(docs_charts, exist_ok=True)
    docs_out = os.path.join(docs_charts, "fig11_splice_and_phenology_audit.png")
    with open(out, "rb") as src, open(docs_out, "wb") as dst:
        dst.write(src.read())
    print("wrote", docs_out)


if __name__ == "__main__":
    draw()
