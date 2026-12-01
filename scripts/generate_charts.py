import os
import re
import csv
import json
import shutil
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.patches import Patch

PROJ_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJ_DIR, "data")
REF_DIR = os.path.join(DATA_DIR, "reference")
CHART_DIR = os.path.join(PROJ_DIR, "charts")
ARTIFACT_DIR = os.environ.get("OUT_ARTIFACT_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "charts"))
os.makedirs(CHART_DIR, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

def parse_hadobs(path):
    out = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            p = line.split()
            if len(p) >= 14 and re.match(r"^\d{4}$", p[0]):
                yr = int(p[0])
                vals = {m: float(p[m]) for m in range(1, 13) if float(p[m]) > -90}
                if float(p[13]) > -90:
                    vals["ann"] = float(p[13])
                out[yr] = vals
    return out

cet = parse_hadobs(os.path.join(REF_DIR, "hadcet_monthly.txt"))
seep = parse_hadobs(os.path.join(REF_DIR, "HadSEEP_monthly_totals.txt"))
swep = parse_hadobs(os.path.join(REF_DIR, "HadSWEP_monthly_totals.txt"))

cet_base = {m: np.mean([cet[y][m] for y in range(1865, 1979) if y in cet and m in cet[y]]) for m in range(1, 13)}
seep_base = {m: np.mean([seep[y][m] for y in range(1873, 1979) if y in seep and m in seep[y]]) for m in range(1, 13)}
swep_base = {m: np.mean([swep[y][m] for y in range(1873, 1979) if y in swep and m in swep[y]]) for m in range(1, 13)}

wanham_ma = list(csv.DictReader(open(os.path.join(DATA_DIR, "wanham_monthly_anomalies_1954_1978.csv"), encoding="utf-8")))
wanham_ann = list(csv.DictReader(open(os.path.join(DATA_DIR, "wanham_annual_totals_1966_1978.csv"), encoding="utf-8")))
wanham_mn = list(csv.DictReader(open(os.path.join(DATA_DIR, "wanham_monthly_numeric_1976_1978.csv"), encoding="utf-8")))
val_res = json.load(open(os.path.join(DATA_DIR, "validation_analysis_results.json"), encoding="utf-8"))

ma_lookup = {(int(r["year"]), int(r["month_num"])): r for r in wanham_ma}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

def save_fig(fig, name):
    p1 = os.path.join(CHART_DIR, name)
    p2 = os.path.join(ARTIFACT_DIR, name)
    fig.savefig(p1, dpi=180, bbox_inches="tight")
    if os.path.abspath(p1) != os.path.abspath(p2): shutil.copy2(p1, p2)
    plt.close(fig)
    print(f"Saved {name}")

# ============================================================================
# FIGURE 1: 25-Year WANHM Symbolic Monthly Heatmap (1954-1978)
# ============================================================================
years = list(range(1954, 1979))
grid_T = np.zeros((25, 12))
grid_R = np.zeros((25, 12))
grid_S = np.zeros((25, 12))
for yi, yr in enumerate(years):
    for mi in range(12):
        r = ma_lookup[(yr, mi + 1)]
        grid_T[yi, mi] = int(r["score_T"])
        grid_R[yi, mi] = int(r["score_R"])
        grid_S[yi, mi] = int(r["score_S"])

fig, axes = plt.subplots(1, 3, figsize=(15, 8.2), sharey=True)
fig.suptitle("Wiltshire Archaeological & Natural History Magazine: 25-Year Monthly Weather Record (1954–1978)\nVisually Transcribed & Standardized Anomaly Scores (−3 = '---' to +3 = '+++'; 1954–55 Rainfall Sign Inverted to Excess/Deficiency)",
             fontsize=12.5, fontweight="bold", y=0.98)

configs = [
    (axes[0], grid_T, "Temperature (T)", "RdBu_r", "Cold (−3)  ←  Normal (0)  →  Warm (+3)"),
    (axes[1], grid_R, "Rainfall (R)", "BrBG", "Dry (−3)  ←  Normal (0)  →  Wet (+3)"),
    (axes[2], grid_S, "Sunshine (S)", "PuOr_r", "Dull (−3)  ←  Normal (0)  →  Sunny (+3)"),
]

bounds = np.arange(-3.5, 4.0, 1.0)
for ax, grid, title, cmap_name, cbar_lbl in configs:
    cmap = plt.get_cmap(cmap_name, 7)
    im = ax.imshow(grid, aspect="auto", cmap=cmap, vmin=-3.5, vmax=3.5)
    ax.set_title(title, pad=8)
    ax.set_xticks(range(12))
    ax.set_xticklabels(MONTHS, rotation=45, ha="right", fontsize=9)
    ax.set_yticks(range(25))
    ax.set_yticklabels([str(y) for y in years], fontsize=9)
    # Divider between Jennings (1954-65) and Rogers (1966-78)
    ax.axhline(11.5, color="black", lw=1.6, ls="--")
    # Annotate cell symbols subtly
    sym_map = {-3: "---", -2: "--", -1: "-", 0: "O", 1: "+", 2: "++", 3: "+++"}
    for yi in range(25):
        for mi in range(12):
            v = int(grid[yi, mi])
            col = "white" if abs(v) >= 2 else "#222222"
            ax.text(mi, yi, sym_map[v], ha="center", va="center", fontsize=6.5, color=col, fontweight="bold" if abs(v) == 3 else "normal")
    cbar = fig.colorbar(im, ax=ax, orientation="horizontal", pad=0.08, fraction=0.04, ticks=[-3, -2, -1, 0, 1, 2, 3])
    cbar.ax.set_xticklabels(["---", "--", "-", "O", "+", "++", "+++"])
    cbar.set_label(cbar_lbl, fontsize=8.5)

# Era labels & key historical callouts
axes[0].text(-0.6, 5.5, "R. A. U. Jennings\n(1954–1965)", rotation=90, va="center", ha="right", fontsize=9, fontweight="bold", color="#444444", transform=axes[0].get_yaxis_transform())
axes[0].text(-0.6, 18.0, "T. E. Rogers\n(1966–1978)", rotation=90, va="center", ha="right", fontsize=9, fontweight="bold", color="#1a4e8a", transform=axes[0].get_yaxis_transform())

# Highlight 1974 Sunshine printer error row
axes[2].add_patch(plt.Rectangle((-0.5, 20 - 0.5), 12, 1, fill=False, edgecolor="#d62728", lw=2.0, ls=":"))
axes[2].text(5.5, 20, "1974: Typesetter error (all 'O')", ha="center", va="center", fontsize=7.5, color="#b30000",
             bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#d62728", alpha=0.88))

# Callout boxes on extremes
axes[0].annotate("1963 Big Freeze", xy=(0.5, 9), xytext=(4.2, 9), fontsize=7.5, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color="black", lw=0.9), bbox=dict(boxstyle="round,pad=0.15", fc="white", alpha=0.85))
axes[0].annotate("1976 Heatwave", xy=(6, 22), xytext=(7.8, 21), fontsize=7.5, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color="black", lw=0.9), bbox=dict(boxstyle="round,pad=0.15", fc="white", alpha=0.85))
axes[1].annotate("Oct 1960 Deluge", xy=(9, 6), xytext=(3.8, 6), fontsize=7.5, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color="black", lw=0.9), bbox=dict(boxstyle="round,pad=0.15", fc="white", alpha=0.85))
axes[1].annotate("Aut 1978 Drought", xy=(9, 24), xytext=(2.5, 23.6), fontsize=7.5, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color="black", lw=0.9), bbox=dict(boxstyle="round,pad=0.15", fc="white", alpha=0.85))

fig.subplots_adjust(wspace=0.10, top=0.88, bottom=0.12)
save_fig(fig, "fig1_wanham_monthly_heatmap_1954_1978.png")

# ============================================================================
# FIGURE 2: Multi-Tier Quantitative Validation of WANHM Records (2x2)
# ============================================================================
fig, axes = plt.subplots(2, 2, figsize=(13.5, 10))
fig.suptitle("Quantitative Validation of the WANHM Symbolic & Annual Weather Records (1954–1978)",
             fontsize=13, fontweight="bold", y=0.98)

# Panel A: Internal calibration (1976-1978 Temperature symbolic score vs actual Marlborough anomaly)
ax = axes[0, 0]
scores_T, anoms_T = [], []
for r in wanham_mn:
    if r["period"] == "Whole Year": continue
    sr = ma_lookup[(int(r["year"]), int(r["month_num"]))]
    scores_T.append(int(sr["score_T"]))
    anoms_T.append(float(r["mean_c"]) - float(r["lt_mean_temp_c"]))

# Box/strip plot by symbol
syms_t = [-2, -1, 0, 1, 2, 3]
sym_lbls = ["--", "-", "O", "+", "++", "+++"]
for s in syms_t:
    vals = [a for sc, a in zip(scores_T, anoms_T) if sc == s]
    jit = np.linspace(-0.12, 0.12, len(vals)) if len(vals) > 1 else [0]
    ax.scatter([s + j for j in jit], vals, s=48, color="#1f77b4", alpha=0.85, edgecolors="white", lw=0.6, zorder=3)
    ax.hlines(np.mean(vals), s - 0.25, s + 0.25, color="#d62728", lw=2.2, zorder=4)
# Threshold guides
for yth in (-1.2, -0.55, 0.5, 1.25, 2.35):
    ax.axhline(yth, color="#cccccc", ls=":", lw=1)
ax.axhline(0, color="#666666", lw=0.8)
ax.set_xticks(syms_t); ax.set_xticklabels(sym_lbls)
ax.set_xlabel("WANHM Printed Temperature Symbol (T. E. Rogers, 1976–1978)")
ax.set_ylabel("Actual Marlborough Monthly Anomaly (°C)")
ax.set_title("A. Internal Calibration: Symbolic Scale vs. Station °C (1976–1978)")
ax.text(0.04, 0.92, "n = 36 months\nPearson r = 0.971\nSpearman ρ = 0.977\nZero bin overlap!",
        transform=ax.transAxes, va="top", fontsize=9, bbox=dict(boxstyle="round", fc="#f4f8fc", ec="#1f77b4"))

# Panel B: External validation of Jennings (1954-65) & Rogers (1966-78) Temp symbols vs HadCET
ax = axes[0, 1]
for era_lbl, y1, y2, col, off in [
    ("Jennings 1954–65 (r = 0.797, ρ = 0.851)", 1954, 1965, "#e67e22", -0.15),
    ("Rogers 1966–78 (r = 0.894, ρ = 0.899)", 1966, 1978, "#1f77b4", +0.15),
]:
    by_s = {}
    for yr in range(y1, y2 + 1):
        for m in range(1, 13):
            sc = int(ma_lookup[(yr, m)]["score_T"])
            by_s.setdefault(sc, []).append(cet[yr][m] - cet_base[m])
    xs = sorted(by_s.keys())
    means = [np.mean(by_s[x]) for x in xs]
    sds = [np.std(by_s[x]) for x in xs]
    ax.errorbar([x + off for x in xs], means, yerr=sds, fmt="o-", color=col, capsize=4, lw=2, ms=6.5, label=era_lbl)
ax.axhline(0, color="#666666", lw=0.8)
ax.set_xticks([-3, -2, -1, 0, 1, 2, 3]); ax.set_xticklabels(["---", "--", "-", "O", "+", "++", "+++"])
ax.set_xlabel("WANHM Monthly Temperature Symbol (mean ± 1 SD)")
ax.set_ylabel("Met Office HadCET Monthly Anomaly (°C)")
ax.set_title("B. External Validation: WANHM Temp Symbols vs. HadCET (1954–1978)")
ax.legend(loc="upper left", fontsize=8.5, frameon=True)

# Panel C: External validation of Rainfall symbols vs HadUKP South-England + 1954-55 sign flip proof!
ax = axes[1, 0]
for era_lbl, y1, y2, col, off, ls in [
    ("Jennings 1954–65 std. (r = 0.842, ρ = 0.862)", 1954, 1965, "#2ca02c", -0.16, "-"),
    ("Rogers 1966–78 (r = 0.892, ρ = 0.897)", 1966, 1978, "#1f77b4", +0.16, "-"),
]:
    by_s = {}
    for yr in range(y1, y2 + 1):
        for m in range(1, 13):
            sc = int(ma_lookup[(yr, m)]["score_R"])
            pct = 50.0 * (seep[yr][m] / seep_base[m] + swep[yr][m] / swep_base[m])
            by_s.setdefault(sc, []).append(pct)
    xs = sorted(by_s.keys())
    ax.errorbar([x + off for x in xs], [np.mean(by_s[x]) for x in xs], yerr=[np.std(by_s[x]) for x in xs],
                fmt="s" + ls, color=col, capsize=4, lw=2, ms=6, label=era_lbl)

# Overlay 1954-1955 RAW (un-inverted) to visually prove the sign flip!
by_raw = {}
for yr in (1954, 1955):
    for m in range(1, 13):
        raw_r = {"-": -1, "O": 0, "+": 1}[ma_lookup[(yr, m)]["raw_R"]]
        pct = 50.0 * (seep[yr][m] / seep_base[m] + swep[yr][m] / swep_base[m])
        by_raw.setdefault(raw_r, []).append(pct)
rxs = sorted(by_raw.keys())
ax.plot(rxs, [np.mean(by_raw[x]) for x in rxs], "x--", color="#d62728", lw=1.8, ms=8, label="1954–55 RAW un-inverted (r = −0.796!)")
ax.axhline(100, color="#666666", lw=0.8)
ax.set_xticks([-3, -2, -1, 0, 1, 2, 3]); ax.set_xticklabels(["---", "--", "-", "O", "+", "++", "+++"])
ax.set_xlabel("WANHM Monthly Rainfall Symbol (mean ± 1 SD)")
ax.set_ylabel("Met Office HadUKP South-England Rain (% of avg)")
ax.set_title("C. External Validation: WANHM Rain Symbols vs. HadUKP + Sign-Flip Proof")
ax.legend(loc="upper left", fontsize=8.3, frameon=True)

# Panel D: Annual symbolic sum vs published Marlborough College annual anomalies (1966-1978)
ax = axes[1, 1]
sx_r, sy_r, yr_lbls = [], [], []
for r in wanham_ann:
    yr = int(r["year"])
    sx_r.append(sum(int(ma_lookup[(yr, m)]["score_R"]) for m in range(1, 13)))
    sy_r.append(float(r["rain_anom_mm"]))
    yr_lbls.append(yr)
ax.scatter(sx_r, sy_r, s=60, color="#2ca02c", edgecolors="white", lw=0.7, zorder=3)
m_sl, m_ic = np.polyfit(sx_r, sy_r, 1)
xline = np.linspace(min(sx_r) - 1, max(sx_r) + 1, 50)
ax.plot(xline, m_sl * xline + m_ic, "--", color="#2ca02c", lw=1.6, alpha=0.8)
for x, y, yl in zip(sx_r, sy_r, yr_lbls):
    if yl == 1975:
        off_pt = (6, -9)
    elif yl == 1976:
        off_pt = (6, 4)
    elif yl == 1967:
        off_pt = (-26, 4)
    else:
        off_pt = (5, 3)
    ax.annotate(str(yl), (x, y), xytext=off_pt, textcoords="offset points", fontsize=8)
ax.axhline(0, color="#888888", lw=0.7); ax.axvline(0, color="#888888", lw=0.7)
ax.set_xlabel("Annual Sum of 12 Monthly WANHM Rainfall Symbols")
ax.set_ylabel("Published Marlborough Annual Rain Anomaly (mm)")
ax.set_title("D. Annual Symbolic Sum vs. Annual Instrumental Totals (1966–1978)")
ax.text(0.04, 0.92, "Annual Symbolic Sum vs. Station Total:\n• Rainfall: r = 0.954 (n = 13)\n• Temperature: r = 0.904 (n = 13)\n• Sunshine: r = 0.979 (n = 12, excl. 1974)",
        transform=ax.transAxes, va="top", fontsize=8.8, bbox=dict(boxstyle="round", fc="#f4fbf4", ec="#2ca02c"))

fig.tight_layout(rect=[0, 0, 1, 0.95])
save_fig(fig, "fig2_wanham_validation_calibration.png")

print('Public chart script stops after fig1 and fig2 (WANHM heatmap and validation).')
