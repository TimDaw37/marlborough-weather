import os, csv, json
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, 'data')
CHART_DIR = os.path.join(BASE, 'charts')
ART_DIR = os.environ.get("OUT_ARTIFACT_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "charts"))

rows = list(csv.DictReader(open(os.path.join(DATA_DIR, 'midas_marlborough_fixed_effects_rural_1921_1996.csv'), encoding='utf-8')))

yrs_mc = [int(r['year']) for r in rows if r['mc_minus_rural_tmean']]
dtx = [float(r['mc_minus_rural_tmax']) for r in rows if r['mc_minus_rural_tmean']]
dtn = [float(r['mc_minus_rural_tmin']) for r in rows if r['mc_minus_rural_tmean']]
dtm = [float(r['mc_minus_rural_tmean']) for r in rows if r['mc_minus_rural_tmean']]

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['DejaVu Sans', 'Arial'],
    'axes.edgecolor': '#333333',
    'axes.linewidth': 0.85,
})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 5.7), gridspec_kw={'width_ratios': [1.28, 1.0]})
fig.patch.set_facecolor('white')

def plot_segs(ax, xs, ys, **kw):
    sx, sy = [xs[0]], [ys[0]]
    first = True
    for i in range(1, len(xs)):
        if xs[i] == xs[i-1] + 1:
            sx.append(xs[i]); sy.append(ys[i])
        else:
            ax.plot(sx, sy, **(kw if first else {k:v for k,v in kw.items() if k!='label'}))
            first = False
            sx, sy = [xs[i]], [ys[i]]
    ax.plot(sx, sy, **(kw if first else {k:v for k,v in kw.items() if k!='label'}))

# --- PANEL A: 1921-1993 Marlborough College minus Composition-Free 6-Station Rural Composite ---
ax1.axvspan(1954, 1978, color='#e6f4f1', alpha=0.65, zorder=0, label='WANHM Report Era (1954–1978)')
ax1.axvspan(1989.5, 1993.5, color='#fde8e8', alpha=0.75, zorder=0)

plot_segs(ax1, yrs_mc, dtx, color='#ca6702', lw=1.7, marker='o', ms=3.3, zorder=4,
          label='ΔTmax (Daytime Highs): mean +0.10°C, −0.049°C/dec')
plot_segs(ax1, yrs_mc, dtm, color='#1b4965', lw=2.0, marker='s', ms=3.4, zorder=5,
          label='ΔTmean (Annual Mean): mean −0.22°C, −0.024°C/dec (p=0.002)')
plot_segs(ax1, yrs_mc, dtn, color='#0a9396', lw=1.7, marker='^', ms=3.5, zorder=4,
          label='ΔTmin (Nighttime Lows): mean −0.54°C, +0.002°C/dec (p=0.88, ZERO UHI!)')

# Linear trend on Tmin (flat!)
lr_tn = stats.linregress(yrs_mc, dtn)
ax1.plot([1921, 1993], [lr_tn.intercept + lr_tn.slope*1921, lr_tn.intercept + lr_tn.slope*1993],
         color='#005f73', lw=1.4, ls='--', zorder=3)

ax1.axhline(0, color='#333333', lw=0.8)
ax1.annotate("Kennet valley cold-air pool\n(Tmin −0.54°C vs rural;\n−0.80°C vs Salisbury Plain;\nZERO UHI trend over 73 yrs)",
             xy=(1937, -0.75), xytext=(1922, -1.28),
             fontsize=7.9, color='#005f73', fontweight='bold',
             bbox=dict(boxstyle='round,pad=0.25', facecolor='white', edgecolor='#0a9396', alpha=0.95),
             arrowprops=dict(arrowstyle='->', color='#005f73', lw=0.9))

ax1.annotate("1965/66 Tmax step\n(−0.33°C, SNHT T=32.7)", xy=(1965.5, -0.15), xytext=(1947, 0.56),
             fontsize=7.8, color='#9c4a1a', fontweight='bold',
             bbox=dict(boxstyle='round,pad=0.22', facecolor='#fffaf0', edgecolor='#ca6702', alpha=0.95),
             arrowprops=dict(arrowstyle='->', color='#ca6702', lw=0.9))

ax1.annotate("1990–93 College Tmax\njump (+0.37°C, SNHT\nT=14.9 on all 3 villages)",
             xy=(1991, 0.35), xytext=(1969, 0.52),
             fontsize=7.7, color='#9b2226', fontweight='bold',
             bbox=dict(boxstyle='round,pad=0.22', facecolor='#fff5f5', edgecolor='#e07a5f', alpha=0.95),
             arrowprops=dict(arrowstyle='->', color='#9b2226', lw=0.9))

ax1.set_xlim(1920, 1995)
ax1.set_ylim(-1.38, 0.80)
ax1.set_xlabel('Year', fontsize=9.8, fontweight='bold')
ax1.set_ylabel('Marlborough College − 6-Station Rural Composite (°C)', fontsize=9.8, fontweight='bold')
ax1.set_title('A. Urban Heat Island & Stability Test (1921–1993, n = 67 yrs)', fontsize=11, fontweight='bold', loc='left', pad=9)
ax1.grid(True, linestyle=':', alpha=0.45)
ax1.legend(loc='upper center', bbox_to_anchor=(0.5, -0.14), fontsize=7.8, frameon=True, facecolor='white', ncol=1)

# --- PANEL B: 1966-1996 triangulation (College vs RAF Lyneham vs rural composite) ---
sub = [r for r in rows if 1966 <= int(r['year']) <= 1996 and r['rural_fe_tmean']]
y_mc = [int(r['year']) for r in sub if r['mc_minus_rural_tmean']]
v_mc = [float(r['mc_minus_rural_tmean']) for r in sub if r['mc_minus_rural_tmean']]
y_ly = [int(r['year']) for r in sub if r['lyneham_tmean']]
v_ly = [float(r['lyneham_tmean']) - float(r['rural_fe_tmean']) for r in sub if r['lyneham_tmean']]
ax2.axvspan(1983.5, 1994.5, color='#edf6f9', alpha=0.8, zorder=0)
ax2.axvspan(1989.5, 1993.5, color='#fde8e8', alpha=0.65, zorder=0)

plot_segs(ax2, y_ly, v_ly, color='#2d6a4f', lw=1.8, marker='D', ms=3.5, zorder=4,
          label='RAF Lyneham − Rural Composite (zero 1984 step: +0.02 → +0.02°C)')
plot_segs(ax2, y_mc, v_mc, color='#1b4965', lw=2.0, marker='s', ms=3.8, zorder=5,
          label='Marlborough College − Rural Composite (jumps in 1990–93)')
ax2.axhline(0, color='#333333', lw=0.85)
ax2.axvline(1983.5, color='#666666', lw=1.0, ls=':')
ax2.axvline(1989.5, color='#9b2226', lw=1.0, ls=':')

ax2.annotate("Lyneham steady vs rural\n(vindicates pre-1984 datum!)", xy=(1984, 0.04), xytext=(1966.5, 0.21),
             fontsize=7.8, color='#2d6a4f', fontweight='bold',
             bbox=dict(boxstyle='round,pad=0.22', facecolor='#f0fff4', edgecolor='#2d6a4f', alpha=0.95),
             arrowprops=dict(arrowstyle='->', color='#2d6a4f', lw=0.9))

ax2.annotate("College jumps +0.20°C\nin 1991–93 while\nLyneham stays flat", xy=(1992, -0.06), xytext=(1970, -0.58),
             fontsize=7.7, color='#9b2226', fontweight='bold',
             bbox=dict(boxstyle='round,pad=0.22', facecolor='#fff5f5', edgecolor='#e07a5f', alpha=0.95),
             arrowprops=dict(arrowstyle='->', color='#9b2226', lw=0.9))

ax2.set_xlim(1965, 1997)
ax2.set_ylim(-0.66, 0.34)
ax2.set_xlabel('Year', fontsize=9.8, fontweight='bold')
ax2.set_ylabel('Station Tmean − 6-Station Rural Composite (°C)', fontsize=9.8, fontweight='bold')
ax2.set_title('B. 1966–1996 triangulation: College and RAF Lyneham', fontsize=11, fontweight='bold', loc='left', pad=9)
ax2.grid(True, linestyle=':', alpha=0.45)
ax2.legend(loc='upper center', bbox_to_anchor=(0.5, -0.14), fontsize=7.8, frameon=True, facecolor='white', ncol=1)

fig.suptitle('Six-Station Rural MIDAS Audit (1921–1996): Testing Marlborough for Urban Heat Island & Site Homogeneity',
             fontsize=12.8, fontweight='bold', y=0.98)
fig.text(0.5, 0.01,
         'Rural Composite (fixed-effects, composition-bias-free): Larkhill (24 km), Porton (32 km), Lambourn (21 km), Letcombe Regis (26 km), Lacock (26 km), Leckford (38 km).',
         ha='center', fontsize=8.2, color='#4a5568', style='italic')

plt.tight_layout(rect=[0, 0.04, 1, 0.94])
for d in (CHART_DIR, ART_DIR):
    p = os.path.join(d, 'fig7_rural_uhi_homogenization_1921_1996.png')
    fig.savefig(p, dpi=220, facecolor='white', bbox_inches='tight')
    print("Saved:", p)
