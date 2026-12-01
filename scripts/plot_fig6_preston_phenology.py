import os, csv, json, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, 'data')
ART_DIR = os.environ.get("OUT_ARTIFACT_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "charts"))
CHART_DIR = os.path.join(BASE, 'charts')
os.makedirs(CHART_DIR, exist_ok=True)

with open(os.path.join(DATA_DIR, 'preston_phenology_summary.json'), encoding='utf-8') as f:
    pdata = json.load(f)

print('Building fig6 from Preston 1865–1873 phenology only.')
slope = pdata['composite_10sp_vs_jfm']['slope_days_per_c']

# Build crisp 2-panel publication figure
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['DejaVu Sans', 'Arial'],
    'axes.edgecolor': '#333333',
    'axes.linewidth': 0.8,
})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.8), gridspec_kw={'width_ratios': [1.05, 1.15]})
fig.patch.set_facecolor('white')

# --- PANEL A: Composite 10-Species Spring Phenology vs JFM Temp (1865-1873) ---
ann = pdata['composite_annual']
xs = np.array([r['jfm_c'] for r in ann])
ys = np.array([r['composite10_doy'] for r in ann])
yrs = [r['year'] for r in ann]

m, b = np.polyfit(xs, ys, 1)
x_line = np.linspace(1.2, 6.2, 100)
y_line = m * x_line + b

# 95% confidence band around regression
n = len(xs)
s_err = np.sqrt(np.sum((ys - (m*xs + b))**2) / (n - 2))
t_crit = 2.365 # df=7, 95% two-tailed
ci = t_crit * s_err * np.sqrt(1/n + (x_line - np.mean(xs))**2 / np.sum((xs - np.mean(xs))**2))

ax1.fill_between(x_line, y_line - ci, y_line + ci, color='#2b6cb0', alpha=0.14, label='95% confidence band')
ax1.plot(x_line, y_line, color='#1a4e8a', linewidth=2.2, label=f'OLS fit: {m:.2f} days/°C (r = {pdata["composite_10sp_vs_jfm"]["r"]:.3f}, p = 0.005)')


# Scatter points colored by cold/mild
colors = ['#2b6cb0' if x < 3.5 else '#d97706' if x > 4.6 else '#2f855a' for x in xs]
ax1.scatter(xs, ys, s=85, c=colors, edgecolors='#1a202c', linewidths=0.9, zorder=5)

# Smart year labels avoiding overlaps
offsets = {
    1865: (6, 4),
    1866: (7, 3),
    1867: (-28, -12),
    1868: (7, -3),
    1869: (-28, -11),
    1870: (7, 3),
    1871: (-30, 5),
    1872: (-30, 6),
    1873: (-28, -10),
}
for yr, x, y in zip(yrs, xs, ys):
    dx, dy = offsets.get(yr, (6, 4))
    ax1.annotate(str(yr), (x, y), xytext=(dx, dy), textcoords='offset points',
                 fontsize=9, fontweight='bold', color='#1a202c')

# Secondary right-side date ticks for DOY clarity
doy_ticks = [50, 60, 70, 80, 90]
doy_labels = ['50\n(19 Feb)', '60\n(1 Mar)', '70\n(11 Mar)', '80\n(21 Mar)', '90\n(31 Mar)']
ax1.set_yticks(doy_ticks)
ax1.set_yticklabels(doy_labels, fontsize=8.5)
ax1.set_xlim(1.1, 6.2)
ax1.set_ylim(47, 94)
ax1.grid(True, linestyle=':', alpha=0.45, color='#888888')
ax1.set_xlabel('Marlborough College Jan–Mar Mean Temperature (°C, Adopted Mean)', fontsize=9.8, fontweight='bold', labelpad=7)
ax1.set_ylabel('10-Species Early/Mid-Spring First Flowering (Day of Year)', fontsize=9.8, fontweight='bold', labelpad=7)
ax1.set_title('A. Composite Spring Flowering vs. Temperature (1865–1873)', fontsize=11, fontweight='bold', pad=10, loc='left')
ax1.legend(loc='lower left', fontsize=8.4, frameon=True, facecolor='white', framealpha=0.92)

# --- PANEL B: Species-level Phenological Sensitivity (14 Visually Verified Species) ---
sp = pdata['species_summary']
# Order from earliest flowering at top to latest at bottom
sp_ordered = list(reversed(sp))
y_pos = np.arange(len(sp_ordered))
slopes = [-s['slope_days_per_c'] for s in sp_ordered] # positive = days earlier per +1°C
rs = [s['r'] for s in sp_ordered]
names = [f"{s['common_name']}  ({s['temp_window']})" for s in sp_ordered]

bar_colors = []
for s in sp_ordered:
    if 'Early' in s['guild']:
        bar_colors.append('#1e6091')
    elif 'Mid' in s['guild']:
        bar_colors.append('#2d936c')
    else:
        bar_colors.append('#b7791f')

bars = ax2.barh(y_pos, slopes, height=0.66, color=bar_colors, edgecolor='#1a202c', linewidth=0.6, alpha=0.9)
ax2.axvline(abs(slope), color='#1a4e8a', linestyle='--', linewidth=1.2, alpha=0.7)
ax2.text(abs(slope) + 0.18, 13.55, f'10-sp composite ({abs(slope):.1f} d/°C)', fontsize=8.1, color='#1a4e8a', va='bottom', fontweight='bold')

for i, (sl, r_val, s) in enumerate(zip(slopes, rs, sp_ordered)):
    sig = '**' if abs(s['t_stat_df7']) >= 3.499 else ('*' if abs(s['t_stat_df7']) >= 2.365 else '')
    ax2.text(sl + 0.18, i, f"{sl:.1f} d/°C  (r={r_val:.2f}{sig})", va='center', ha='left', fontsize=8.2, color='#1a202c')

ax2.set_yticks(y_pos)
ax2.set_yticklabels(names, fontsize=8.8)
ax2.set_xlim(0, 15.2)
ax2.set_ylim(-0.7, 14.3)
ax2.grid(True, axis='x', linestyle=':', alpha=0.45, color='#888888')
ax2.set_xlabel('Flowering Advance per +1°C Seasonal Warming (days / °C)', fontsize=9.8, fontweight='bold', labelpad=7)
ax2.set_title('B. Species-Level Thermal Sensitivity (Early → Late Spring)', fontsize=11, fontweight='bold', pad=10, loc='left')

leg_patches = [
    mpatches.Patch(color='#1e6091', label='Early spring (Jan–Feb)'),
    mpatches.Patch(color='#2d936c', label='Mid spring (Mar–Apr)'),
    mpatches.Patch(color='#b7791f', label='Late spring (May–Jun)'),
]
ax2.legend(handles=leg_patches, loc='center right', bbox_to_anchor=(0.99, 0.21), fontsize=8.1, frameon=True, facecolor='white', framealpha=0.95, title='Flowering Guild (* p<0.05, ** p<0.01)', title_fontsize=7.8)

fig.suptitle("Victorian Ecological Validation: Rev. T. A. Preston's Marlborough College Phenology Tables (1865–1873)",
             fontsize=12.8, fontweight='bold', y=0.98)
fig.text(0.5, 0.01,
         "Source: Visually verified from MCNHS Report No. 18 (Christmas 1873, pp. 96–160) and the Marlborough College 1865–1883 instrumental summaries.",
         ha='center', fontsize=8.2, color='#4a5568', style='italic')

plt.tight_layout(rect=[0, 0.035, 1, 0.94])
for out_dir in (CHART_DIR, ART_DIR):
    out_p = os.path.join(out_dir, 'fig6_preston_phenology_1865_1873.png')
    fig.savefig(out_p, dpi=220, facecolor='white')
    print("Saved:", out_p)
