import os
import re
import csv
import json
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wanham_figures import extract_figures

PROJ_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRATCH_DIR = os.path.join(os.environ.get("SCRATCH_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scratch")), 'scratch')
DATA_DIR = os.path.join(PROJ_DIR, "data")
ART_DIR = os.path.join(PROJ_DIR, "articles")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(ART_DIR, exist_ok=True)

MONTH_ORDER = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
SYM_TO_SCORE = {"---": -3, "--": -2, "-": -1, "O": 0, "0": 0, "+": 1, "++": 2, "+++": 3}
INVERT_SYM = {"---": "+++", "--": "++", "-": "+", "O": "O", "0": "O", "+": "-", "++": "--", "+++": "---"}

def norm_sym(s):
    if s is None:
        return ""
    s = str(s).strip().replace("—", "-").replace("–", "-").replace(" ", "")
    if s == "0":
        return "O"
    return s

def f_to_c(f):
    return round((f - 32.0) * 5.0 / 9.0, 2) if f is not None else None

def in_to_mm(inches):
    return round(inches * 25.4, 1) if inches is not None else None

# Verified exact starting leaf number for each report on Internet Archive (/page/leaf{N}/mode/1up)
VERIFIED_START_LEAF = {
    1954: 36, 1955: 466, 1956: 150, 1957: 173, 1958: 357, 1959: 544,
    1960: 103, 1961: 315, 1962: 572, 1963: 230, 1964: 184, 1965: 128,
    1966: 169, 1967: 143, 1968: 169, 1969: 25, 1970: 28, 1971: 26,
    1972: 38, 1973: 48, 1974: 29, 1975: 18, 1976: 23, 1977: 23, 1978: 25,
}

def clean_prose_text(raw, year, author):
    """Light cleanup of scan artifacts while preserving original narrative wording."""
    text = raw
    # Fix known OCR header artifacts
    text = re.sub(r'THE\s+WEATHER\s+OF\s+1065', 'THE WEATHER OF 1965', text)
    text = re.sub(r'THE\s+WEATHER\s+OF\s+10967', 'THE WEATHER OF 1967', text)
    text = re.sub(r'THE\s+WEATHER\s+OF\s+1956!', 'THE WEATHER OF 1956', text)
    text = re.sub(r'THE\s+WEATHER\s+OF\s+1957!', 'THE WEATHER OF 1957', text)
    text = re.sub(r'THE\s+WEATHER\s+OF\s+1959,', 'THE WEATHER OF 1959', text)
    # Remove hyphenation across line breaks & mid-word hOCR line splits
    text = re.sub(r'(\w)-\s*\n+\s*(\w)', r'\1\2', text)
    text = re.sub(r'([a-z]{2,})\s*\n\n+([a-z]{1,4}\b)', r'\1\2', text)
    # Remove isolated page-number / signature lines
    lines = text.splitlines()
    cleaned_lines = []
    for ln in lines:
        s = ln.strip()
        if re.match(r'^(?:VOL\.\s*LVII|11A|433|119g|\\-|\|)$', s):
            continue
        cleaned_lines.append(ln)
    text = "\n".join(cleaned_lines)
    # Collapse excessive blank lines
    text = re.sub(r'\n{3,}', '\n\n', text).strip()
    return text

def extract_narrative_only(raw, year):
    """Return narrative paragraphs (excluding raw OCR table blocks)."""
    txt = clean_prose_text(raw, year, "")
    if year <= 1965:
        # Cut right before the raw OCR monthly table begins (keep the explanatory legend sentence above it)
        m = re.search(r'(?im)^\s*(?:T\.\s*R\.|R\.\s*T\.|Te\s+sR|ae\s+R\.|Ab\s+R|qt\s+R\.|R\s*\.\s*S|Jan\.|January\b)', txt)
        body = txt[:m.start()].strip() if m else txt
        # Preserve 1965 Note about Marlborough College century records
        if year == 1965:
            nm = re.search(r'(Note\.\s+The\s+Marlborough\s+College[\s\S]+?records\.)', txt)
            if nm:
                body += "\n\n" + re.sub(r'\s+', ' ', nm.group(1)).strip()
        # Strip heading + byline from narrative body
        body = re.sub(r'^THE\s+WEATHER[^\n]*\n+(?:by\s+[^\n]*\n+)?', '', body, flags=re.I).strip()
        return body
    elif year <= 1975:
        # For 1966-1975, table is at the top and narrative begins right after "comparable positive meanings."
        m = re.search(r'comparable\s+positive\s+meanin\s*gs\.?', txt, re.I)
        if m:
            body = txt[m.end():].strip()
            # Remove leading page number if any
            body = re.sub(r'^\d{1,3}\s*\n+', '', body).strip()
            return body
        return txt
    else:
        # 1976, 1977, 1978: narrative is cleanly separable from tables
        if year == 1976:
            m = re.search(r'Most\s+of\s+us,\s+whether', txt)
            body = txt[m.start():].strip() if m else txt
            # Remove the 1969-1976 embedded table OCR lines cleanly
            body = re.sub(r'Year\s+Marlborough\s+Rainfall[\s\S]*?Total:\s*5854\.6mm', '[See verified 1969–1976 Marlborough Rainfall table below]', body)
            return body
        elif year == 1977:
            m = re.search(r'Six\s+out\s+of\s+the\s+last', txt)
            e = re.search(r'THE\s+WEATHER\s+FOR\s+1977\s*\n+\s*Month\s+Av\.Max', txt)
            body = txt[m.start():e.start()].strip() if (m and e) else txt
            body = re.sub(r'Deviations\s+from\s+mean\s+annual\s+figures[\s\S]*?Decade\s+balance[^\n]*', '[See verified 1968–1977 Deviations table below]', body)
            return body
        elif year == 1978:
            m = re.search(r'On\s+the\s+whole,\s+1978', txt)
            e = re.search(r'\n\s*Month\s+Temperature\s+Rainfall', txt)
            body = txt[m.start():e.start()].strip() if (m and e) else txt
            return body

def main():
    t54_65 = json.load(open(os.path.join(SCRATCH_DIR, "transcribed_1954_1965.json"), encoding="utf-8"))
    t66_75 = json.load(open(os.path.join(SCRATCH_DIR, "transcribed_1966_1975.json"), encoding="utf-8"))
    t76_78 = json.load(open(os.path.join(SCRATCH_DIR, "transcribed_1976_1978.json"), encoding="utf-8"))
    prose_list = json.load(open(os.path.join(SCRATCH_DIR, "prose_extracted.json"), encoding="utf-8"))
    prose_by_yr = {}
    for p in prose_list:
        lf = VERIFIED_START_LEAF[p["year"]]
        p["ia_url"] = f"https://archive.org/details/{p['id']}/page/leaf{lf}/mode/1up"
        prose_by_yr[p["year"]] = p

    # --- 1. Build monthly symbolic anomalies (1954-1978 = 300 rows) + yearly symbolic rows ---
    monthly_sym_rows = []
    yearly_sym_rows = []

    for yr in range(1954, 1979):
        p = prose_by_yr[yr]
        ys = str(yr)
        if yr <= 1965:
            d = t54_65[ys]
            author = d.get("author", "R. A. U. Jennings")
            pages = d.get("pages", "")
            col_order = "".join(d.get("column_order", ["T", "R", "S"]))
            sign_conv = d.get("sign_convention", "excess_deficiency")
            months = d["months"]
            whole = d.get("whole_year")
            note_base = d.get("print_note", "")
            if sign_conv == "better_worse":
                note_base = ("1954-1955 used '+'=better/'-'=worse; std_R is inverted so '+'=wetter. " + note_base).strip()
        elif yr <= 1975:
            d = t66_75[ys]
            author = d.get("author", "T. E. Rogers")
            pages = d.get("pages", "")
            col_order = "TRS"
            sign_conv = "excess_deficiency"
            months = d["months"]
            whole = None
            note_base = d.get("print_note", "")
        else:
            d = t76_78[ys]["symbolic_anomaly_table"]
            author = "T. E. Rogers"
            pages = {1976: "19-21", 1977: "19-21", 1978: "21-22"}[yr]
            col_order = "TRS"
            sign_conv = "excess_deficiency"
            months = d["months"]
            whole = None
            note_base = d.get("print_note", "")

        assert len(months) == 12, f"Expected 12 months for {yr}, got {len(months)}"
        for idx, m in enumerate(months, 1):
            rT = norm_sym(m.get("T"))
            rR = norm_sym(m.get("R"))
            rS = norm_sym(m.get("S"))
            sT = rT
            sR = INVERT_SYM.get(rR, rR) if sign_conv == "better_worse" else rR
            sS = rS
            monthly_sym_rows.append({
                "year": yr,
                "month_num": idx,
                "month": MONTH_ORDER[idx - 1],
                "volume": p["vol"],
                "pages": pages,
                "author": author,
                "raw_column_order": col_order,
                "raw_sign_convention": sign_conv,
                "raw_T": rT,
                "raw_R": rR,
                "raw_S": rS,
                "std_T": sT,
                "std_R": sR,
                "std_S": sS,
                "score_T": SYM_TO_SCORE.get(sT, ""),
                "score_R": SYM_TO_SCORE.get(sR, ""),
                "score_S": SYM_TO_SCORE.get(sS, ""),
                "remark": m.get("remark", "") or "",
                "data_note": note_base,
            })

        if whole:
            rT = norm_sym(whole.get("T"))
            rR = norm_sym(whole.get("R"))
            rS = norm_sym(whole.get("S"))
            sR = INVERT_SYM.get(rR, rR) if sign_conv == "better_worse" else rR
            yearly_sym_rows.append({
                "year": yr, "volume": p["vol"], "author": author,
                "std_T": rT, "std_R": sR, "std_S": rS,
                "remark": whole.get("remark", "") or "",
            })

    with open(os.path.join(DATA_DIR, "wanham_monthly_anomalies_1954_1978.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(monthly_sym_rows[0].keys()))
        w.writeheader()
        w.writerows(monthly_sym_rows)

    # --- 2. Build annual numerical totals (1966-1978 = 13 rows) ---
    annual_rows = []
    for yr in range(1966, 1979):
        p = prose_by_yr[yr]
        ys = str(yr)
        if yr <= 1975:
            d = t66_75[ys]
            pages = d["pages"]
            tot = d["totals"]
            avg = d["marlborough_avg"]
            tc, tf = tot["temp_c"], tot["temp_f"]
            rmm, rin = tot["rain_mm"], tot["rain_in"]
            sh = tot["sun_hrs"]
            atc, atf = avg["temp_c"], avg["temp_f"]
            armm, arin = avg["rain_mm"], avg["rain_in"]
            ash = avg["sun_hrs"]
        else:
            d = t76_78[ys]["symbolic_anomaly_table"]
            pages = {1976: "19-21", 1977: "19-21", 1978: "21-22"}[yr]
            tot = d[f"totals_for_{yr}"]
            avg = d["yearly_average_figures_marlborough"]
            tc, tf = tot["temperature_c"], tot["temperature_f"]
            rmm, rin = tot["rainfall_mm"], tot["rainfall_ins"]
            sh = tot["sunshine_hrs"]
            atc, atf = avg["temperature_c"], avg["temperature_f"]
            armm, arin = avg["rainfall_mm"], avg["rainfall_ins"]
            ash = avg["sunshine_hrs"]

        tc_std = tc if tc is not None else f_to_c(tf)
        atc_std = atc if atc is not None else f_to_c(atf)
        rmm_std = rmm if rmm is not None else in_to_mm(rin)
        armm_std = armm if armm is not None else in_to_mm(arin)

        annual_rows.append({
            "year": yr,
            "volume": p["vol"],
            "pages": pages,
            "author": "T. E. Rogers",
            "station": "Marlborough College",
            "printed_temp_c": tc if tc is not None else "",
            "printed_temp_f": tf if tf is not None else "",
            "temp_c_std": tc_std,
            "printed_rain_mm": rmm if rmm is not None else "",
            "printed_rain_in": rin if rin is not None else "",
            "rain_mm_std": rmm_std,
            "sun_hrs": sh,
            "avg_temp_c_std": atc_std,
            "avg_rain_mm_std": armm_std,
            "avg_sun_hrs": ash,
            "temp_anom_c": round(tc_std - atc_std, 2),
            "rain_anom_mm": round(rmm_std - armm_std, 1),
            "rain_pct_of_avg": round(100.0 * rmm_std / armm_std, 1),
            "sun_anom_hrs": round(sh - ash, 1),
            "sun_pct_of_avg": round(100.0 * sh / ash, 1),
            "ia_identifier": p["id"],
            "ia_url": p["ia_url"],
        })

    with open(os.path.join(DATA_DIR, "wanham_annual_totals_1966_1978.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(annual_rows[0].keys()))
        w.writeheader()
        w.writerows(annual_rows)

    # --- 3. Build 1976-1978 full monthly numerical table (36 monthly + 3 annual rows) ---
    num_rows = []
    for yr in (1976, 1977, 1978):
        ys = str(yr)
        tt = t76_78[ys]["temperature_table"]
        rt = t76_78[ys]["rainfall_and_sunshine_table"]
        lt_ty = tt.get("long_term_baseline_years_actual", tt.get("long_term_baseline_years"))
        lt_ry = rt.get("long_term_rain_baseline_years_actual", rt.get("long_term_rain_baseline_years"))
        lt_sy = rt.get("long_term_sun_baseline_years")
        note = " | ".join(x for x in [tt.get("print_note", ""), rt.get("print_note", "")] if x)

        for idx in range(12):
            tm = tt["months"][idx]
            rm = rt["months"][idx]
            num_rows.append({
                "year": yr,
                "period": MONTH_ORDER[idx],
                "month_num": idx + 1,
                "av_max_c": tm["av_max_c"],
                "av_min_c": tm["av_min_c"],
                "mean_c": tm["mean_c"],
                "air_frost_days": tm["air_frost_days"],
                "abs_max_c": tm["abs_max_c"],
                "abs_min_c": tm["abs_min_c"],
                "lt_mean_temp_c": tm["long_term_mean_c"],
                "lt_temp_years": lt_ty,
                "rain_days": rm["rain_days"],
                "rainfall_mm": rm["rainfall_mm"],
                "lt_mean_rain_mm": rm["long_term_rain_mm"],
                "lt_rain_years": lt_ry,
                "sun_hrs": rm["sun_hrs"],
                "sun_estimated": rm["sun_estimated"],
                "sunless_days": rm["sunless_days"] if rm["sunless_days"] is not None else "",
                "lt_mean_sun_hrs": rm["long_term_sun_hrs"],
                "lt_sun_years": lt_sy,
                "print_note": "",
            })
        tw = tt["whole_year"]
        rw = rt["whole_year"]
        num_rows.append({
            "year": yr,
            "period": "Whole Year",
            "month_num": 0,
            "av_max_c": "",
            "av_min_c": "",
            "mean_c": tw["mean_c"],
            "air_frost_days": tw["air_frost_days"],
            "abs_max_c": tw["abs_max_c"],
            "abs_min_c": tw["abs_min_c"],
            "lt_mean_temp_c": tw["long_term_mean_c"],
            "lt_temp_years": lt_ty,
            "rain_days": rw["rain_days"],
            "rainfall_mm": rw["rainfall_mm"],
            "lt_mean_rain_mm": rw["long_term_rain_mm"],
            "lt_rain_years": lt_ry,
            "sun_hrs": rw["sun_hrs"],
            "sun_estimated": yr in (1977, 1978),
            "sunless_days": rw["sunless_days"] if rw["sunless_days"] is not None else "",
            "lt_mean_sun_hrs": rw["long_term_sun_hrs"],
            "lt_sun_years": lt_sy,
            "print_note": note,
        })

    with open(os.path.join(DATA_DIR, "wanham_monthly_numeric_1976_1978.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(num_rows[0].keys()))
        w.writeheader()
        w.writerows(num_rows)

    # --- 4. Embedded multi-year summary tables (1969-1976 rainfall & 1968-1977 deviations) ---
    with open(os.path.join(DATA_DIR, "wanham_marlborough_rainfall_1969_1976.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["year", "rainfall_mm", "source_report_year", "source_volume"])
        w.writeheader()
        for r in t76_78["table_1969_1976_rainfall"]["years"]:
            w.writerow({"year": r["year"], "rainfall_mm": r["rainfall_mm"], "source_report_year": 1976, "source_volume": 72})

    with open(os.path.join(DATA_DIR, "wanham_marlborough_deviations_1968_1977.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["year", "temp_dev_c", "rain_dev_mm", "sun_dev_hrs", "baseline_temp_c", "baseline_rain_mm", "baseline_sun_hrs", "source_report_year", "source_volume"])
        w.writeheader()
        bm = t76_78["table_1968_1977_deviations"]["annual_means"]
        for r in t76_78["table_1968_1977_deviations"]["years"]:
            w.writerow({
                "year": r["year"],
                "temp_dev_c": r["temperature_dev_c"],
                "rain_dev_mm": r["rainfall_dev_mm"],
                "sun_dev_hrs": r["sunshine_dev_hrs"],
                "baseline_temp_c": bm["temperature_c"],
                "baseline_rain_mm": bm["rainfall_mm"],
                "baseline_sun_hrs": bm["sunshine_hrs"],
                "source_report_year": 1977,
                "source_volume": 73,
            })

    # --- 5. Prose extremes & quantitative mentions CSV (1954-1978) ---
    prose_rows = []
    unified_reports = []
    md_parts = [
        "# Wiltshire Archaeological and Natural History Magazine — Annual Weather Reports (1954–1978)\n",
        "Complete archive of the 25 consecutive annual county weather reports published in the Natural History Section of *The Wiltshire Archaeological and Natural History Magazine* (Vols. 56–74), sourced from the Biodiversity Heritage Library / Internet Archive scans.\n",
        "- **All tables** in this archive have been visually transcribed and verified from the original page scans (not raw OCR).\n",
        "- **Prose paragraphs** are drawn from the BHL/IA text layer with minor scan-artifact cleanup.\n",
        "- **1979 note (Vol. 75, 1980):** *\"Editorial note: the Weather Report for 1979 has been held over.\"* No further annual weather reports appeared in Vols. 76–106.\n",
        "---\n",
    ]

    for yr in range(1954, 1979):
        p = prose_by_yr[yr]
        ys = str(yr)
        narr = extract_narrative_only(p["raw_article_ocr"], yr)
        if yr <= 1965:
            meta_d = t54_65[ys]
            author = meta_d.get("author", "R. A. U. Jennings")
            pages = meta_d.get("pages", "")
            title = f"The Weather of {yr}"
        elif yr <= 1975:
            meta_d = t66_75[ys]
            author = meta_d.get("author", "T. E. Rogers")
            pages = meta_d.get("pages", "")
            title = f"The Weather {'of' if yr <= 1971 else 'for'} {yr}"
        else:
            meta_d = t76_78[ys]
            author = "T. E. Rogers"
            pages = {1976: "19-21", 1977: "19-21", 1978: "21-22"}[yr]
            title = f"The Weather for {yr}"

        # Extract quantitative mentions from narrative only (so OCR table garbage isn't included!)
        # (wanham_figures reads decimal points the OCR garbled, skips years and range hyphens, and drops anything implausible.)
        _fig, _dropped = extract_figures(narr)
        temps, rains, suns = _fig["temps"], _fig["rains"], _fig["suns"]
        # Records are stored as short factual labels ("driest since 1938"), not as sentence fragments.
        recs = list(dict.fromkeys(f"{m.group(1).lower()} since {m.group(2)}" for m in re.finditer(r'(driest|wettest|warmest|coldest|coolest|sunniest|dullest|mildest|hottest|lowest|highest|least|most)[^\.]{0,75}?since\s+(\d{4}(?:/\d{2,4})?)', narr, re.I)))
        frosts = list(dict.fromkeys(re.sub(r'\s+', ' ', x).strip() for x in re.findall(r'[^\.]{0,45}(?:air[\s\-]?frost|ground[\s\-]?frost|screen[\s\-]?frost|snow)[^\.]{0,55}', narr, re.I)))[:4]
        rdays = list(dict.fromkeys(re.sub(r'\s+', ' ', x).strip() for x in re.findall(r'[^\.]{0,35}(?:rain[\s\-]?days?|wet\s+days?|sunless\s+days?|measurable\s+falls)[^\.]{0,45}', narr, re.I)))[:4]

        prose_rows.append({
            "year": yr,
            "volume": p["vol"],
            "pages": pages,
            "author": author,
            "narrative_words": len(narr.split()),
            "temp_mentions": " ; ".join(temps),
            "rain_mentions": " ; ".join(rains),
            "sun_mentions": " ; ".join(suns),
            "frost_snow_mention_count": len(frosts),          # counts only; the report sentences are not published
            "rainday_sunless_mention_count": len(rdays),
            "record_comparisons": " ; ".join(recs),
            "ia_url": p["ia_url"],
        })

        # Build Markdown section for this year
        md_parts.append(f"## {title} (Vol. {p['vol']}, pp. {pages})\n")
        md_parts.append(f"**Author:** {author} | **Source scan:** [{p['id']}]({p['ia_url']})\n")
        md_parts.append(narr + "\n")

        # Append verified symbolic table
        yr_months = [r for r in monthly_sym_rows if r["year"] == yr]
        if yr <= 1965:
            conv_lbl = "*Sign convention: `+` = better, `-` = worse (1954–1955; Rainfall inverted in standardized CSV)*" if yr <= 1955 else "*Sign convention: `+` = excess, `-` = deficiency, `O` = nearly normal*"
            md_parts.append(f"### Monthly Summary Table ({yr})\n{conv_lbl}\n")
            md_parts.append("| Month | T (raw) | R (raw) | S (raw) | Remark |")
            md_parts.append("|---|:---:|:---:|:---:|---|")
            for m in yr_months:
                md_parts.append(f"| {m['month']} | `{m['raw_T']}` | `{m['raw_R']}` | `{m['raw_S']}` | {m['remark']} |")
            wy = next((w for w in yearly_sym_rows if w["year"] == yr), None)
            if wy:
                md_parts.append(f"| **Whole Year** | `{wy['std_T']}` | `{wy['std_R']}` | `{wy['std_S']}` | {wy['remark']} |")
            md_parts.append("")
        else:
            ar = next(a for a in annual_rows if a["year"] == yr)
            md_parts.append(f"### Monthly Anomaly Table & Annual Marlborough Totals ({yr})\n")
            md_parts.append("| Month | Temperature | Rainfall | Sunshine |")
            md_parts.append("|---|:---:|:---:|:---:|")
            for m in yr_months:
                md_parts.append(f"| {m['month']} | `{m['std_T']}` | `{m['std_R']}` | `{m['std_S']}` |")
            t_disp = f"{ar['printed_temp_c']}°C ({ar['printed_temp_f']}°F)" if ar['printed_temp_c'] != "" else f"{ar['printed_temp_f']}°F ({ar['temp_c_std']}°C)"
            r_disp = f"{ar['printed_rain_mm']} mm ({ar['printed_rain_in']} in)" if ar['printed_rain_mm'] != "" else f"{ar['printed_rain_in']} in ({ar['rain_mm_std']} mm)"
            md_parts.append(f"\n- **Totals for {yr} (Marlborough):** Mean Temp {t_disp} | Rainfall {r_disp} | Sunshine {ar['sun_hrs']} hrs")
            md_parts.append(f"- **Marlborough Long-Term Avg:** Mean Temp {ar['avg_temp_c_std']}°C | Rainfall {ar['avg_rain_mm_std']} mm | Sunshine {ar['avg_sun_hrs']} hrs\n")
            if yr == 1974:
                md_parts.append("> *Note: Vol. 70 p. 13 printed `O` for all 12 months under Sunshine despite the prose noting a sunny April and May (original typesetter error).*\n")

        # For 1976-1978, also include full monthly numerical tables!
        if yr >= 1976:
            yr_nums = [r for r in num_rows if r["year"] == yr]
            md_parts.append(f"### Full Monthly Instrumental Tables — Marlborough ({yr})\n")
            md_parts.append("| Period | Av. Max (°C) | Av. Min (°C) | Mean (°C) | Air Frost | Abs Max (°C) | Abs Min (°C) | LT Mean (°C) | Rain Days | Rain (mm) | LT Rain (mm) | Sun (hrs) | Sunless Days | LT Sun (hrs) |")
            md_parts.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
            for r in yr_nums:
                sun_s = f"({r['sun_hrs']})" if (r["sun_estimated"] and r["period"] != "Whole Year") else str(r["sun_hrs"])
                md_parts.append(
                    f"| {r['period']} | {r['av_max_c']} | {r['av_min_c']} | {r['mean_c']} | {r['air_frost_days']} | "
                    f"{r['abs_max_c']} | {r['abs_min_c']} | {r['lt_mean_temp_c']} | {r['rain_days']} | {r['rainfall_mm']} | "
                    f"{r['lt_mean_rain_mm']} | {sun_s} | {r['sunless_days']} | {r['lt_mean_sun_hrs']} |"
                )
            md_parts.append("")
            if yr == 1976:
                md_parts.append("**Embedded 8-Year Marlborough Rainfall Table (1969–1976):** " +
                                ", ".join(f"{x['year']}: {x['rainfall_mm']} mm" for x in t76_78["table_1969_1976_rainfall"]["years"]) +
                                f" — **Total: {t76_78['table_1969_1976_rainfall']['total_mm']} mm**.\n")
            if yr == 1977:
                md_parts.append("**Embedded 10-Year Annual Deviations Table (1968–1977):** Decade balance `+2.2°C`, `-618 mm`, `+500 hrs` (see `data/wanham_marlborough_deviations_1968_1977.csv`).\n")

        md_parts.append("---\n")

        unified_reports.append({
            "year": yr,
            "volume": p["vol"],
            "pages": pages,
            "title": title,
            "author": author,
            "ia_identifier": p["id"],
            "ia_url": p["ia_url"],
            "narrative": narr,
            "symbolic_months": yr_months,
            "annual_totals": next((a for a in annual_rows if a["year"] == yr), None),
            "monthly_numeric": [r for r in num_rows if r["year"] == yr] if yr >= 1976 else None,
        })

    with open(os.path.join(DATA_DIR, "wanham_prose_extremes_1954_1978.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(prose_rows[0].keys()))
        w.writeheader()
        w.writerows(prose_rows)

    # The public JSON omits the report narratives. The full version stays local in data/private/ (gitignored).
    PRIVATE_DIR = os.path.join(DATA_DIR, "private")
    os.makedirs(PRIVATE_DIR, exist_ok=True)
    with open(os.path.join(PRIVATE_DIR, "wanham_weather_1954_1978_with_narrative.json"), "w", encoding="utf-8") as f:
        json.dump({"reports": unified_reports}, f, indent=2)
    public_reports = [{k: v for k, v in r.items() if k != "narrative"} for r in unified_reports]
    with open(os.path.join(DATA_DIR, "wanham_weather_1954_1978.json"), "w", encoding="utf-8") as f:
        json.dump({
            "source": "The Wiltshire Archaeological and Natural History Magazine (Vols. 56-74, Biodiversity Heritage Library / Internet Archive)",
            "years_covered": "1954-1978 (25 consecutive reports; 1979 held over in Vol. 75 and series ceased)",
            "station": "Marlborough College (continuous meteorological records since 1865; sunshine since 1882)",
            "narrative_note": "The report narratives are not included in this public file. See articles/wanham_weather_1954_1978_summaries.md for year-by-year summaries with links to the page scans.",
            "reports": public_reports,
            "embedded_tables": {
                "marlborough_rainfall_1969_1976": t76_78["table_1969_1976_rainfall"],
                "marlborough_deviations_1968_1977": t76_78["table_1968_1977_deviations"],
            },
        }, f, indent=2)

    with open(os.path.join(ART_DIR, "wanham_weather_reports_1954_1978.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md_parts))

    print("ALL DATASETS BUILT SUCCESSFULLY!")
    print(f"  monthly anomalies: {len(monthly_sym_rows)} rows")
    print(f"  annual totals:     {len(annual_rows)} rows")
    print(f"  1976-78 numeric:   {len(num_rows)} rows")
    print(f"  prose extremes:    {len(prose_rows)} rows")

if __name__ == "__main__":
    main()
