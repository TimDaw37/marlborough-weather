import os, csv, json

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
ART_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'articles')

errors = []
warnings = []

# 1. Validate monthly anomalies (300 rows = 25 years x 12 months)
with open(os.path.join(DATA_DIR, "wanham_monthly_anomalies_1954_1978.csv"), encoding="utf-8") as f:
    ma = list(csv.DictReader(f))
assert len(ma) == 300, f"Expected 300 rows, got {len(ma)}"
years_ma = sorted(set(int(r["year"]) for r in ma))
assert years_ma == list(range(1954, 1979)), f"Years mismatch: {years_ma}"
valid_syms = {"---", "--", "-", "O", "+", "++", "+++"}
for r in ma:
    for col in ("std_T", "std_R", "std_S"):
        if r[col] not in valid_syms:
            errors.append(f"Invalid symbol {r['year']}-{r['month']} {col}={r[col]!r}")
    # Verify 1954-1955 rainfall inversion
    if int(r["year"]) in (1954, 1955):
        assert r["raw_sign_convention"] == "better_worse"
        if r["raw_R"] == "+": assert r["std_R"] == "-"
        if r["raw_R"] == "-": assert r["std_R"] == "+"

# 2. Validate annual totals (13 rows = 1966-1978)
with open(os.path.join(DATA_DIR, "wanham_annual_totals_1966_1978.csv"), encoding="utf-8") as f:
    at = list(csv.DictReader(f))
assert len(at) == 13, f"Expected 13 annual rows, got {len(at)}"
for r in at:
    yr = int(r["year"])
    tc = float(r["temp_c_std"])
    rmm = float(r["rain_mm_std"])
    sh = float(r["sun_hrs"])
    # Sanity ranges for Marlborough, Wiltshire
    assert 7.5 <= tc <= 10.5, f"{yr} temp out of range: {tc}"
    assert 500 <= rmm <= 1200, f"{yr} rain out of range: {rmm}"
    assert 1000 <= sh <= 1900, f"{yr} sun out of range: {sh}"
    # If both C and F printed, check conversion within 0.15°F
    if r["printed_temp_c"] and r["printed_temp_f"]:
        calc_f = float(r["printed_temp_c"]) * 9 / 5 + 32
        if abs(calc_f - float(r["printed_temp_f"])) > 0.2:
            warnings.append(f"{yr} C/F mismatch: {r['printed_temp_c']}C -> {calc_f:.2f}F vs {r['printed_temp_f']}F")
    if r["printed_rain_mm"] and r["printed_rain_in"]:
        calc_in = float(r["printed_rain_mm"]) / 25.4
        if abs(calc_in - float(r["printed_rain_in"])) > 0.15:
            warnings.append(f"{yr} mm/in mismatch: {r['printed_rain_mm']}mm -> {calc_in:.2f}in vs {r['printed_rain_in']}in")

# 3. Validate 1976-1978 monthly numeric table (39 rows = 3 x (12+1))
with open(os.path.join(DATA_DIR, "wanham_monthly_numeric_1976_1978.csv"), encoding="utf-8") as f:
    mn = list(csv.DictReader(f))
assert len(mn) == 39, f"Expected 39 numeric rows, got {len(mn)}"
for yr in (1976, 1977, 1978):
    months = [r for r in mn if int(r["year"]) == yr and r["period"] != "Whole Year"]
    wy = [r for r in mn if int(r["year"]) == yr and r["period"] == "Whole Year"][0]
    assert len(months) == 12
    # Check monthly (av_max + av_min)/2 vs mean_c
    for m in months:
        avg = (float(m["av_max_c"]) + float(m["av_min_c"])) / 2.0
        if abs(avg - float(m["mean_c"])) > 0.1:
            warnings.append(f"{yr}-{m['period']} mean mismatch: ({m['av_max_c']}+{m['av_min_c']})/2={avg:.2f} vs {m['mean_c']}")
    # Check annual sums
    sum_rain = round(sum(float(m["rainfall_mm"]) for m in months), 1)
    assert abs(sum_rain - float(wy["rainfall_mm"])) < 0.05, f"{yr} rain sum {sum_rain} != {wy['rainfall_mm']}"
    sum_rdays = sum(int(m["rain_days"]) for m in months)
    assert sum_rdays == int(wy["rain_days"]), f"{yr} rain days {sum_rdays} != {wy['rain_days']}"
    sum_frost = sum(int(m["air_frost_days"]) for m in months)
    assert sum_frost == int(wy["air_frost_days"]), f"{yr} frost days {sum_frost} != {wy['air_frost_days']}"
    sum_sun = round(sum(float(m["sun_hrs"]) for m in months), 1)
    if abs(sum_sun - float(wy["sun_hrs"])) > 0.5:
        warnings.append(f"{yr} sun sum {sum_sun} != printed {wy['sun_hrs']} (documented original print discrepancy)")

# 4. Cross-check 1966-1978 annual rainfall vs 1969-1976 embedded table
with open(os.path.join(DATA_DIR, "wanham_marlborough_rainfall_1969_1976.csv"), encoding="utf-8") as f:
    r69 = {int(r["year"]): float(r["rainfall_mm"]) for r in csv.DictReader(f)}
for r in at:
    yr = int(r["year"])
    if yr in r69:
        diff = abs(float(r["rain_mm_std"]) - r69[yr])
        if diff > 1.5:
            warnings.append(f"{yr} annual rain {r['rain_mm_std']}mm vs 1976 8-yr table {r69[yr]}mm (diff={diff:.1f}mm)")

# 5. Check unified JSON & Markdown archive exist and are non-empty
j = json.load(open(os.path.join(DATA_DIR, "wanham_weather_1954_1978.json"), encoding="utf-8"))
assert len(j["reports"]) == 25
assert all("narrative" not in r for r in j["reports"]), "public JSON must not contain report narratives"
# The verbatim transcription is kept local (gitignored); check it only when present. Always check the public summaries.
verbatim = os.path.join(ART_DIR, "wanham_weather_reports_1954_1978.md")
if os.path.exists(verbatim):
    md = open(verbatim, encoding="utf-8").read()
    for yr in range(1954, 1979):
        assert f"The Weather {'of' if yr <= 1971 else 'for'} {yr}" in md, f"Missing {yr} in Markdown"
summ = open(os.path.join(ART_DIR, "wanham_weather_1954_1978_summaries.md"), encoding="utf-8").read()
for yr in range(1954, 1979):
    assert f"## {yr}\n" in summ, f"Missing {yr} in summaries"

print(f"VALIDATION COMPLETE: {len(errors)} errors, {len(warnings)} warnings.")
for e in errors: print("  ERROR:", e)
for w in warnings: print("  WARN:", w)
if errors:
    raise SystemExit(1)
