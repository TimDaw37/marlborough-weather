#!/usr/bin/env python3
"""
Several ways of looking at the Marlborough annual mean temperature series, each also applied to
Central England Temperature (HadCET) at the same years as a sense check.

Writes  data/marlborough_trend_views.json   (results and fitted curves, used by the explorer)
        charts/fig9_marlborough_trend_views.png

Views
  a  Straight line (ordinary least squares; 95% range widened for year-to-year persistence).
  b  Smooth curve: LOESS (local straight lines, tricube weights, 30% of the years in each window) and a
     centred 30-year running mean.
  c  Step changes: flat segments with jumps at breakpoints found by exact least-squares dynamic
     programming (optimal partitioning), minimum 15 observed years per segment, number of breakpoints
     chosen by BIC (0 to 4). Breakpoint ranges come from a block bootstrap of the residuals.
  d  Hinge: two straight lines joined at one year, the year chosen by least squares (minimum 15 years each
     side), with a block-bootstrap range for the hinge year and the two slopes.
  e  CO2: annual temperature against ln(CO2), with the share of variance explained (R squared).
CO2 comes from data/reference/co2_annual_1865_2025.csv (scripts/fetch_co2_reference.py).
Nothing here is a causal test. The views summarise shape; different shapes do not prove different causes.
Usage: python scripts/build_trend_views.py
"""
import csv, json, math, os, textwrap
import numpy as np
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")
MIN_SEG = 15
KMAX = 4
BOOT = 400
BLOCK = 5
LOESS_FRAC = 0.30
RNG = np.random.default_rng(20261201)

# ---------------------------------------------------------------- data
rows = list(csv.DictReader(open(os.path.join(D, "marlborough_master_1865_2025_annual.csv"), encoding="utf-8")))
YEARS = np.array([int(r["year"]) for r in rows])
T = np.array([float(r["mean_temp_c_raw"]) if r["mean_temp_c_raw"] else np.nan for r in rows])
CET = np.array([float(r["hadcet_c"]) if r["hadcet_c"] else np.nan for r in rows])
co2m = {int(r["year"]): float(r["co2_ppm"]) for r in csv.DictReader(open(os.path.join(D, "reference", "co2_annual_1865_2025.csv"), encoding="utf-8"))}
CO2 = np.array([co2m[y] for y in YEARS])
LNC = np.log(CO2 / 280.0)
obs = ~np.isnan(T) & ~np.isnan(CET)
X = YEARS[obs].astype(float)


def r1(res):
    return float(np.sum(res[1:] * res[:-1]) / np.sum(res ** 2)) if len(res) > 3 else 0.0


def ols(x, y):
    n = len(x)
    A = np.vstack([np.ones(n), x - x.mean()]).T
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    fit = A @ beta
    res = y - fit
    sse = float(res @ res)
    sxx = float(((x - x.mean()) ** 2).sum())
    rho = max(0.0, r1(res))
    neff = max(4.0, n * (1 - rho) / (1 + rho))
    se = math.sqrt(sse / (n - 2) / sxx) * math.sqrt((n - 2) / (neff - 2))
    tcrit = stats.t.ppf(0.975, neff - 2)
    slope = beta[1]
    return dict(slope=slope, lo=slope - tcrit * se, hi=slope + tcrit * se, intercept_at_mean=beta[0], xmean=float(x.mean()),
                sse=sse, r2=1 - sse / float(((y - y.mean()) ** 2).sum()), n=n, lag1=rho, neff=neff)


def line_at(f, xs):
    return f["intercept_at_mean"] + f["slope"] * (xs - f["xmean"])


def loess_fit(x, y, xe, frac=LOESS_FRAC, want_trace=False):
    n = len(x)
    k = max(5, int(math.ceil(frac * n)))
    out = np.empty(len(xe))
    trace = 0.0
    for i, x0 in enumerate(xe):
        d = np.abs(x - x0)
        h = np.sort(d)[k - 1]
        w = np.clip(1 - (d / (h + 1e-12)) ** 3, 0, None) ** 3
        A = np.vstack([np.ones(n), x - x0]).T
        WA = A * w[:, None]
        M = np.linalg.inv(A.T @ WA)
        lrow = (M @ WA.T)[0]          # smoother weights for the value at x0
        out[i] = lrow @ y
        if want_trace:
            j = np.where(x == x0)[0]
            if len(j):
                trace += lrow[j[0]]
    return (out, trace) if want_trace else out


def running_mean(years_all, x, y, half_back=14, half_fwd=15, need=20):
    out = np.full(len(years_all), np.nan)
    for i, yr in enumerate(years_all):
        m = (x >= yr - half_back) & (x <= yr + half_fwd)
        if m.sum() >= need and yr - half_back >= years_all[0] and yr + half_fwd <= years_all[-1]:
            out[i] = y[m].mean()
    return out


def step_dp(y, K, m=MIN_SEG):
    """Exact least-squares partition of y into K+1 segments (each >= m points). Returns (sse, break indices)."""
    n = len(y)
    s1 = np.concatenate([[0], np.cumsum(y)])
    s2 = np.concatenate([[0], np.cumsum(y * y)])

    def cost(i, j):  # segment y[i:j]
        ln = j - i
        return s2[j] - s2[i] - (s1[j] - s1[i]) ** 2 / ln
    INF = 1e18
    best = [[INF] * (n + 1) for _ in range(K + 1)]
    arg = [[0] * (n + 1) for _ in range(K + 1)]
    for j in range(m, n + 1):
        best[0][j] = cost(0, j)
    for k in range(1, K + 1):
        for j in range((k + 1) * m, n + 1):
            bj, ba = INF, 0
            for i in range(k * m, j - m + 1):
                v = best[k - 1][i] + cost(i, j)
                if v < bj:
                    bj, ba = v, i
            best[k][j], arg[k][j] = bj, ba
    cuts, j = [], n
    for k in range(K, 0, -1):
        i = arg[k][j]
        cuts.append(i)
        j = i
    return best[K][n], sorted(cuts)


def step_model(y, K, cuts):
    edges = [0] + list(cuts) + [len(y)]
    fit = np.empty(len(y))
    means = []
    for a, b in zip(edges[:-1], edges[1:]):
        fit[a:b] = y[a:b].mean()
        means.append(float(y[a:b].mean()))
    return fit, means, edges


def choose_steps(y, m=MIN_SEG, kmax=KMAX):
    n = len(y)
    res = []
    for K in range(0, kmax + 1):
        if (K + 1) * m > n:
            break
        sse, cuts = step_dp(y, K, m) if K else (float(((y - y.mean()) ** 2).sum()), [])
        bic = n * math.log(sse / n) + (2 * K + 1) * math.log(n)
        res.append(dict(K=K, sse=sse, cuts=cuts, bic=bic))
    return min(res, key=lambda r: r["bic"]), res


def block_resample(res):
    n = len(res)
    out = []
    while len(out) < n:
        s = int(RNG.integers(0, n - BLOCK + 1))
        out.extend(res[s:s + BLOCK])
    return np.array(out[:n])


def hinge_fit(x, y, m=MIN_SEG):
    best = None
    for tau in range(int(x[m]), int(x[-m - 1]) + 1):
        A = np.vstack([np.ones(len(x)), x - tau, np.maximum(0, x - tau)]).T
        beta, *_ = np.linalg.lstsq(A, y, rcond=None)
        r = y - A @ beta
        sse = float(r @ r)
        if best is None or sse < best["sse"]:
            best = dict(tau=tau, a=beta[0], b1=beta[1], b2=beta[2], sse=sse)
    return best


def hinge_at(h, xs):
    return h["a"] + h["b1"] * (xs - h["tau"]) + h["b2"] * np.maximum(0, xs - h["tau"])


def pct(a, lo=5, hi=95):
    return [round(float(np.percentile(a, lo)), 2), round(float(np.percentile(a, hi)), 2)]


def analyse(y, name):
    n = len(y)
    sst = float(((y - y.mean()) ** 2).sum())
    out = {"n": n}
    # a. line
    f = ols(X, y)
    out["linear"] = dict(per_decade=round(f["slope"] * 10, 3), ci95=[round(f["lo"] * 10, 3), round(f["hi"] * 10, 3)],
                         r2=round(f["r2"], 3), lag1=round(f["lag1"], 2), params=2)
    lin_all = line_at(f, YEARS.astype(float))
    # b. smooth
    lo, tr = loess_fit(X, y, X, want_trace=True)
    sse_l = float(((y - lo) ** 2).sum())
    loe_all = loess_fit(X, y, YEARS.astype(float))
    rm = running_mean(YEARS, X, y)
    ok = ~np.isnan(loe_all)
    last30 = (loe_all[-1] - loe_all[-31]) / 3.0
    out["smooth"] = dict(loess_frac=LOESS_FRAC, edf=round(tr, 1), r2=round(1 - sse_l / sst, 3),
                         loess_first=round(float(loe_all[0]), 2), loess_last=round(float(loe_all[-1]), 2),
                         last30_per_decade=round(float(last30), 2), params=round(tr, 1))
    # c. steps
    pick, allk = choose_steps(y)
    fit_s, means, edges = step_model(y, pick["K"], pick["cuts"])
    cuts_years = [int(X[c]) for c in pick["cuts"]]
    resid = y - fit_s
    rho = max(0.0, r1(resid))
    neff = max(5.0, n * (1 - rho) / (1 + rho))
    segs = []
    boots = {c: [] for c in range(len(cuts_years))}
    bmeans = {s: [] for s in range(pick["K"] + 1)}
    if pick["K"]:
        for _ in range(BOOT):
            ys = fit_s + block_resample(resid)
            sse_b, cb = step_dp(ys, pick["K"])
            for c, ci in enumerate(cb):
                boots[c].append(X[ci])
            _, mb, _ = step_model(ys, pick["K"], cb)
            for s, v in enumerate(mb):
                bmeans[s].append(v)
    for s, (a, b) in enumerate(zip(edges[:-1], edges[1:])):
        sd = float(np.std(y[a:b], ddof=1))
        segs.append(dict(start=int(X[a]), end=int(X[b - 1]), n=b - a, mean=round(means[s], 2),
                         se=round(sd / math.sqrt(max(3.0, (b - a) * (1 - rho) / (1 + rho))), 2),
                         mean_range90=pct(bmeans[s]) if pick["K"] else None))
    out["steps"] = dict(k=pick["K"], breakpoints=[dict(first_year_of_new_segment=cuts_years[c],
                                                          range90=([int(np.percentile(boots[c], 5)), int(np.percentile(boots[c], 95))] if boots[c] else None),
                                                          jump=round(means[c + 1] - means[c], 2)) for c in range(len(cuts_years))],
                        segments=segs, r2=round(1 - pick["sse"] / sst, 3), params=2 * pick["K"] + 1,
                        bic_by_k={str(r["K"]): round(r["bic"], 1) for r in allk}, min_segment=MIN_SEG)
    out["steps"]["by_k"] = {str(r["K"]): dict(bic=round(r["bic"], 1), breakpoints=[int(X[c]) for c in r["cuts"]]) for r in allk}
    # sensitivity: minimum 20
    p20, _ = choose_steps(y, m=20)
    out["steps"]["min20"] = dict(k=p20["K"], breakpoints=[int(X[c]) for c in p20["cuts"]])
    step_all = np.empty(len(YEARS))
    edges_years = [-1e9] + [X[c] for c in pick["cuts"]] + [1e9]
    for i, yr in enumerate(YEARS):
        for s in range(pick["K"] + 1):
            if edges_years[s] <= yr < edges_years[s + 1]:
                step_all[i] = means[s]
    # d. hinge
    h = hinge_fit(X, y)
    bt, b1s, b2s = [], [], []
    fit_h = hinge_at(h, X)
    res_h = y - fit_h
    for _ in range(BOOT):
        hb = hinge_fit(X, fit_h + block_resample(res_h))
        bt.append(hb["tau"]); b1s.append(hb["b1"] * 10); b2s.append((hb["b1"] + hb["b2"]) * 10)
    out["hinge"] = dict(year=h["tau"], year_range90=[int(np.percentile(bt, 5)), int(np.percentile(bt, 95))],
                        slope_before_per_decade=round(h["b1"] * 10, 3), slope_before_range90=pct(b1s),
                        slope_after_per_decade=round((h["b1"] + h["b2"]) * 10, 3), slope_after_range90=pct(b2s),
                        r2=round(1 - h["sse"] / sst, 3), params=4)
    hinge_all = hinge_at(h, YEARS.astype(float))
    # e. CO2
    lc = LNC[obs]
    fc = ols(lc, y)
    fit_c = fc["intercept_at_mean"] + fc["slope"] * (LNC - lc.mean())
    f61 = ols(lc[X >= 1961], y[X >= 1961])
    out["co2"] = dict(r2=round(fc["r2"], 3), r=round(math.sqrt(fc["r2"]), 3), per_doubling=round(fc["slope"] * math.log(2), 2),
                      per_doubling_ci95=[round(fc["lo"] * math.log(2), 2), round(fc["hi"] * math.log(2), 2)],
                      r2_1961_2025=round(f61["r2"], 3), params=2, intercept_at_mean=round(float(fc["intercept_at_mean"]), 4),
                      slope_per_unit_ln=round(float(fc["slope"]), 4), mean_ln=round(float(lc.mean()), 4))
    # model comparison
    def bic(sse, k): return n * math.log(sse / n) + k * math.log(n)
    cmp_ = [("Straight line", f["sse"], 2), ("LOESS (30%)", sse_l, tr), ("Step changes", pick["sse"], 2 * pick["K"] + 1),
            ("Hinge", h["sse"], 4), ("ln CO2", fc["sse"], 2)]
    out["comparison"] = [dict(model=m_, r2=round(1 - s / sst, 3), rmse=round(math.sqrt(s / n), 3), params=round(p, 1), bic=round(bic(s, p), 1)) for m_, s, p in cmp_]
    curves = dict(linear=lin_all, loess=loe_all, running30=rm, steps=step_all, hinge=hinge_all, co2fit=fit_c)
    return out, curves


resT, curT = analyse(T[obs], "Marlborough")
resC, curC = analyse(CET[obs], "HadCET")
offset = float(np.mean(T[obs] - CET[obs]))

rd = lambda a: [None if (v is None or (isinstance(v, float) and math.isnan(v))) else round(float(v), 3) for v in a]
out = {
    "about": ("Five views of the same annual mean temperature series, each also applied to HadCET at the same years. "
              "They summarise shape; they do not test causes. Step changes and a smooth CO2-driven rise can fit similar data."),
    "method": dict(min_segment_years=MIN_SEG, max_breakpoints=KMAX, breakpoint_selection="BIC", bootstrap=f"{BOOT} moving-block resamples of the residuals (block {BLOCK})",
                   loess=f"local straight lines, tricube weights, {int(LOESS_FRAC*100)}% of observed years per window",
                   co2="Law Dome spline to 1958, NOAA Mauna Loa from 1959 (data/reference/co2_annual_1865_2025.csv)",
                   series="mean_temp_c_raw in data/marlborough_master_1865_2025_annual.csv; HadCET at the same years; years without a Marlborough value are skipped"),
    "years_used": int(obs.sum()),
    "cet_offset_c": round(offset, 2),
    "marlborough": resT, "cet": resC,
    "series": dict(year=[int(y) for y in YEARS], marlborough=rd(T), cet=rd(CET), co2_ppm=rd(CO2),
                   fits_marlborough={k: rd(v) for k, v in curT.items()}, fits_cet={k: rd(v) for k, v in curC.items()}),
}
with open(os.path.join(D, "marlborough_trend_views.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, separators=(",", ":"))
print(json.dumps({k: out["marlborough"][k] for k in ("linear", "smooth", "steps", "hinge", "co2")}, indent=1)[:3500])
print("CET:", json.dumps({k: out["cet"][k] for k in ("linear", "steps", "hinge", "co2")}, indent=0)[:2500])
print("comparison (Marlborough):", out["marlborough"]["comparison"])

# ---------------------------------------------------------------- static figure
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, axs = plt.subplots(3, 2, figsize=(13, 13.5))
col = "#1b4965"; cc = "#8d99a6"
def base(ax, title):
    ax.scatter(YEARS[obs], T[obs], s=10, color=col, alpha=0.65, zorder=3, label="Marlborough annual mean")
    ax.set_title(textwrap.fill(title, 66), fontsize=10, loc="left"); ax.set_ylabel("°C"); ax.grid(alpha=0.25); ax.set_xlim(1862, 2028)
yrs = YEARS.astype(float)
m_ = resT; c_ = resC
ax = axs[0, 0]; base(ax, f"a. Straight line: {m_['linear']['per_decade']:+.2f} °C per decade (95%: {m_['linear']['ci95'][0]:+.2f} to {m_['linear']['ci95'][1]:+.2f}); R² {m_['linear']['r2']}")
ax.plot(YEARS, curT["linear"], color="#9b2226", lw=2); ax.plot(YEARS, curC["linear"] + offset, color=cc, ls="--", lw=1.5, label=f"HadCET, same method ({c_['linear']['per_decade']:+.2f}/dec), shifted {offset:+.2f}")
ax.legend(fontsize=8, loc="upper left")
ax = axs[0, 1]; base(ax, f"b. Smooth curves: LOESS and 30-year running mean; last 30 years {m_['smooth']['last30_per_decade']:+.2f} °C/dec")
ax.plot(YEARS, curT["loess"], color="#d1495b", lw=2.2, label="LOESS (30% window)"); ax.plot(YEARS, curT["running30"], color="#16384f", lw=2, ls=":", label="30-year running mean (centred)")
ax.plot(YEARS, curC["loess"] + offset, color=cc, ls="--", lw=1.5, label="HadCET LOESS, shifted"); ax.legend(fontsize=8, loc="upper left")
ax = axs[1, 0]
bp = m_["steps"]["breakpoints"]
ttl = "c. Step changes: " + (", ".join(str(b["first_year_of_new_segment"]) for b in bp) if bp else "no breakpoint selected") + f" (BIC, min {MIN_SEG} yrs); R² {m_['steps']['r2']}"
base(ax, ttl)
ax.step(YEARS, curT["steps"], where="post", color="#9b2226", lw=2.2)
ax.step(YEARS, curC["steps"] + offset, where="post", color=cc, ls="--", lw=1.5, label="HadCET steps, shifted")
for b in bp:
    ax.axvline(b["first_year_of_new_segment"] - 0.5, color="#9b2226", alpha=0.35, ls=":")
    if b["range90"]: ax.axvspan(b["range90"][0] - 0.5, b["range90"][1] - 0.5, color="#9b2226", alpha=0.08)
for s in m_["steps"]["segments"]:
    ax.text((s["start"] + s["end"]) / 2, s["mean"] - 0.45, f"{s['mean']:.2f}", ha="center", fontsize=8.5, color="#9b2226")
ax.legend(fontsize=8, loc="upper left")
ax = axs[1, 1]; h = m_["hinge"]
base(ax, f"d. Hinge at {h['year']} (90%: {h['year_range90'][0]}–{h['year_range90'][1]}): {h['slope_before_per_decade']:+.2f} then {h['slope_after_per_decade']:+.2f} °C/dec; R² {h['r2']}")
ax.plot(YEARS, curT["hinge"], color="#9b2226", lw=2.2); ax.plot(YEARS, curC["hinge"] + offset, color=cc, ls="--", lw=1.5, label=f"HadCET hinge {c_['hinge']['year']}, shifted"); ax.legend(fontsize=8, loc="upper left")
ax = axs[2, 0]; base(ax, f"e. CO2 on a second axis; R² of temperature on ln CO2 = {m_['co2']['r2']}")
ax2 = ax.twinx(); ax2.plot(YEARS, CO2, color="#6c757d", lw=2, ls="--"); ax2.set_ylabel("CO2 (ppm)", color="#6c757d")
ax.plot(YEARS, curT["co2fit"], color="#9b2226", lw=1.6, alpha=0.8)
ax = axs[2, 1]
ax.scatter(LNC[obs], T[obs], s=14, c=YEARS[obs], cmap="viridis", alpha=0.85)
xx = np.linspace(LNC[obs].min(), LNC[obs].max(), 50); ax.plot(xx, m_["co2"]["intercept_at_mean"] + m_["co2"]["slope_per_unit_ln"] * (xx - m_["co2"]["mean_ln"]), color="#9b2226", lw=2)
ax.set_xlabel("ln(CO2 / 280 ppm)"); ax.set_ylabel("°C")
ax.set_title(textwrap.fill(f"Temperature against ln CO2: R² {m_['co2']['r2']} (HadCET {c_['co2']['r2']}); {m_['co2']['per_doubling']:+.2f} °C per doubling*", 66), fontsize=10, loc="left"); ax.grid(alpha=0.25)
fig.suptitle("Marlborough annual mean temperature, 1865–2025: five ways to describe the shape", fontsize=14, y=0.995)
fig.text(0.5, 0.005, "Dots: Marlborough annual means (years with a complete record). Grey dashed: HadCET at the same years under the same method, shifted by the mean difference. "
         "*A fit to a shared upward trend, not a test of cause; the slope lumps together everything that rose with CO2. "
         "Step models and a smooth CO2-driven rise can fit similar data.", ha="center", fontsize=8, wrap=True)
fig.tight_layout(rect=[0, 0.02, 1, 0.985])
fig.savefig(os.path.join(ROOT, "charts", "fig9_marlborough_trend_views.png"), dpi=130)
print("wrote charts/fig9_marlborough_trend_views.png")
