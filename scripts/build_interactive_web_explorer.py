"""Build the interactive page: docs/index.html (and the copy in web/).

The page leads with the WANHM weather reports (1954–1978), then the 160-year evidence, the trend views and a grouped list of every
public file (taken from git when available). Reads data/ and articles/; writes docs/index.html, on-site reading pages under docs/,
and web/marlborough_160yr_climate_explorer.html.
Usage: python scripts/build_interactive_web_explorer.py
"""
import os, csv, json, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, 'data')
WEB_DIR = os.path.join(BASE, 'web')
os.makedirs(WEB_DIR, exist_ok=True)

# 1. Load verified datasets to bake into the self-contained interactive HTML explorer (web/ & docs/index.html)
import glob
MASTER_FP = sorted(glob.glob(os.path.join(DATA_DIR, 'marlborough_master_1865_*_annual.csv')))[-1]
TRENDS = json.load(open(os.path.join(DATA_DIR, 'marlborough_trends_summary.json'), encoding='utf-8'))
OVL = json.load(open(os.path.join(DATA_DIR, 'haduk_college_overlap_stats.json'), encoding='utf-8'))
LAST = TRENDS['series_end']

master_rows = []
with open(MASTER_FP, newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        yr = int(r['year'])
        master_rows.append({
            'y': yr,
            'tp': float(r['mean_temp_c_raw']) if r['mean_temp_c_raw'] else None,
            'td': float(r['mean_temp_c_hom_college_1984']) if r['mean_temp_c_hom_college_1984'] else None,
            'ts': r['temp_source'],
            'r': float(r['rain_mm_college_equiv']) if r['rain_mm_college_equiv'] else None,
            'rs': r['rain_source'],
            'hc': float(r['hadcet_c']) if r['hadcet_c'] else None,
            'hs': float(r['hadseep_mm']) if r['hadseep_mm'] else None,
            'n': r['notes'],
        })

wan_mo = []
with open(os.path.join(DATA_DIR, 'wanham_monthly_anomalies_1954_1978.csv'), newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        wan_mo.append({
            'y': int(r['year']),
            'm': int(r['month_num']),
            'mn': r['month'],
            't': int(r['score_T']) if r['score_T'] != '' else None,
            'r': int(r['score_R']) if r['score_R'] != '' else None,
            's': int(r['score_S']) if r['score_S'] != '' else None,
            'ts': r.get('raw_T', ''),
            'rs': r.get('raw_R', ''),
            'ss': r.get('raw_S', ''),
            'g': r.get('gloss', '') or r.get('notes', ''),
            'au': r.get('author', ''),
        })

wan_prose = {}
with open(os.path.join(DATA_DIR, 'wanham_prose_extremes_1954_1978.csv'), newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        yr = int(r['year'])
        wan_prose[yr] = {
            'vol': r.get('volume', ''),
            'au': r.get('author', ''),
            'hl': ' | '.join(f"{lbl}: {r[k]}" for lbl, k in (('Temperatures', 'temp_mentions'), ('Rainfall', 'rain_mentions'), ('Sunshine', 'sun_mentions'), ('Records', 'record_comparisons')) if r.get(k)),
        }

preston_sum = json.load(open(os.path.join(DATA_DIR, 'preston_phenology_summary.json'), encoding='utf-8'))
preston_rows = []
with open(os.path.join(DATA_DIR, 'preston_phenology_1865_1873.csv'), newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        preston_rows.append({
            'num': int(r['preston_num']),
            'sp': r['common_name'],
            'lat': r['latin_name'],
            'y': int(r['year']),
            'm': int(r['month']),
            'd': int(r['day']),
            'doy': int(r['doy']),
            'jf': float(r['mc_jf_c']),
            'jfm': float(r['mc_jfm_c']),
            'fma': float(r['mc_fma_c']),
            'mam': float(r['mc_mam_c']),
            't6c': float(r['preston_prev6wk_temp_c']),
        })

# All 124 Preston species, built by scripts/preston124/build_dataset.py
P124 = json.load(open(os.path.join(DATA_DIR, 'preston_phenology_124_summary.json'), encoding='utf-8'))
P124_SUM = P124['summary']
assert P124_SUM['n_species'] == 124
p124_obs = {}
with open(os.path.join(DATA_DIR, 'preston_phenology_124_observations.csv'), newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        fl = lambda k: float(r[k]) if r[k] != '' else None
        p124_obs.setdefault(int(r['table_no']), []).append([
            int(r['year']), int(r['doy']) if r['doy'] else None, r['first_flower_date'][5:],
            1 if r['preston_query'] else 0, fl('prev6wk_temp_c'), fl('prev6wk_temp_f'), fl('prev6wk_rain_mm_per_day'),
            int(r['prev6wk_rainy_days']) if r['prev6wk_rainy_days'] else None, fl('college_window_temp_c'),
            r['flowering_start'][5:], r['flowering_end'][5:], r['flag'], r['flag_note']])
p124_sp = [{
    'n': s_['table_no'], 'lat': s_['latin_name_as_printed'], 'com': s_['common_name_as_printed'], 'mod': s_['modern_name'],
    'msrc': s_['modern_name_source'], 'pg': s_['page'], 'leaf': s_['ia_leaf'], 'md': s_['mean_first_flower_dayno'],
    'ml': s_['mean_first_flower'], 'e': s_['earliest_dayno'], 'l': s_['latest_dayno'], 'rg': s_['range_days'],
    'k': s_['sens_college_days_per_c'], 'lo': s_['sens_college_lo95'], 'hi': s_['sens_college_hi95'], 'r': s_['r_college'],
    'p': s_['p_college'], 'ny': s_['n_college'], 'win': s_['college_window'], 'k6': s_['sens_prev6wk_days_per_c'],
    'dbt': s_['n_doubtful_values'], 'q': s_['n_preston_queries'], 'obs': p124_obs[s_['table_no']]} for s_ in P124['species']]
# public download copies for the site (GitHub Pages serves docs/)
import shutil
os.makedirs(os.path.join(BASE, 'docs', 'data'), exist_ok=True)
for _fn in ('preston_phenology_124_observations.csv', 'preston_phenology_124_species.csv', 'preston_phenology_124_flags.csv', 'preston_phenology_124.xlsx', 'marlborough_master_1865_2025_annual.csv'):
    shutil.copyfile(os.path.join(DATA_DIR, _fn), os.path.join(BASE, 'docs', 'data', _fn))
os.makedirs(os.path.join(BASE, 'docs', 'charts'), exist_ok=True)
_fig11 = os.path.join(BASE, 'charts', 'fig11_splice_and_phenology_audit.png')
if os.path.isfile(_fig11):
    shutil.copyfile(_fig11, os.path.join(BASE, 'docs', 'charts', 'fig11_splice_and_phenology_audit.png'))

payload = {
    'p124': p124_sp,
    'master': master_rows,
    'wanham': wan_mo,
    'prose': wan_prose,
    'preston_sum': preston_sum,
    'preston_rows': preston_rows,
}


# 1b. Trend views, WANHM year index, and the grouped contents of every public file
import ast, subprocess
TV = json.load(open(os.path.join(DATA_DIR, 'marlborough_trend_views.json'), encoding='utf-8'))
payload['tv'] = TV

# 1c. Days and nights (maximum and minimum), built by scripts/build_maxmin_series.py
MM_SUM = json.load(open(os.path.join(DATA_DIR, 'marlborough_maxmin_summary.json'), encoding='utf-8'))
_mm = list(csv.DictReader(open(os.path.join(DATA_DIR, 'marlborough_maxmin_annual_1865_2025.csv'), newline='', encoding='utf-8')))
def _mv(r, k):
    return float(r[k]) if r[k] != '' else None
payload['mm'] = {
    'y': [int(r['year']) for r in _mm],
    'tx': [_mv(r, 'tmax_c') for r in _mm], 'tn': [_mv(r, 'tmin_c') for r in _mm],
    'px': [_mv(r, 'tmax_c_pre1984_site') for r in _mm], 'pn': [_mv(r, 'tmin_c_pre1984_site') for r in _mm],
    'hx': [_mv(r, 'haduk_cell_tmax_c') for r in _mm], 'hn': [_mv(r, 'haduk_cell_tmin_c') for r in _mm],
    'cx': [_mv(r, 'hadcet_tmax_c') for r in _mm], 'cn': [_mv(r, 'hadcet_tmin_c') for r in _mm],
    'stats': {k: MM_SUM[k] for k in ('overlap_stats', 'college_minus_haduk_by_era', 'period_means', 'trends_c_per_decade')},
}
def mm_paragraph():
    """Plain-English headline, every number taken from marlborough_maxmin_summary.json."""
    ch = {(c['from'], c['to']): c for c in MM_SUM['changes_between_period_means']['haduk_cell']}[('1884-1913', '1996-2025')]
    t = MM_SUM['trends_c_per_decade']; h = t['haduk_cell']; c = t['hadcet']
    full, since61 = h['1884-2025'], h['1961-2025']
    cet_all = all(v['tmax']['per_decade'] > v['tmin']['per_decade'] for v in c.values())
    col = MM_SUM['period_means']['college_measured_1921_1993']
    dn = col['1984-1993']['tmin'] - col['1921-1950']['tmin']; dx = col['1984-1993']['tmax'] - col['1921-1950']['tmax']
    # The wording below is only true if the data say so; stop the build if a future rebuild changes the picture.
    assert ch['tmin'] > ch['tmax'], 'headline claims nights warmed more over 1884-1913 to 1996-2025'
    assert full['dtr']['ci95_low'] <= 0 <= full['dtr']['ci95_high'], 'headline says the full-record trends are not different'
    assert dn > 0 > dx, 'headline claims College minima rose while maxima fell to 1984-93'
    assert since61['dtr']['ci95_low'] > 0, 'headline claims days warmed faster since 1961'
    sg = lambda v, d=2: ('+' if v >= 0 else '\u2212') + f'{abs(v):.{d}f}'
    p = (f"<strong>The short answer: nights did warm a little more than days over the whole record, but only the early part of the record fits the idea that warming is mainly warmer nights.</strong> "
         f"At the Marlborough grid cell the average night warmed by {ch['tmin']:.2f}\u00a0\u00b0C and the average day by {ch['tmax']:.2f}\u00a0\u00b0C between 1884\u20131913 and 1996\u20132025. "
         f"Over 1884\u20132025 the straight-line trends are {sg(full['tmin']['per_decade'], 3)} (nights) and {sg(full['tmax']['per_decade'], 3)} (days) \u00b0C per decade, which are not statistically different. "
         f"The College\u2019s own thermometers show the night-led pattern up to the 1980s: the mean minimum rose {dn:.2f}\u00a0\u00b0C from 1921\u201350 to 1984\u201393 while the mean maximum fell {abs(dx):.2f}\u00a0\u00b0C (as measured, before the 1984 site move is allowed for). "
         f"Since 1961 it has reversed: days have warmed faster than nights, {sg(since61['tmax']['per_decade'], 3)} against {sg(since61['tmin']['per_decade'], 3)}\u00a0\u00b0C per decade, "
         f"so the gap between day and night has widened by {sg(since61['dtr']['per_decade'], 3)}\u00a0\u00b0C per decade (95% range {sg(since61['dtr']['ci95_low'], 2)} to {sg(since61['dtr']['ci95_high'], 2)}). "
         + ("Central England shows the same: days warmed faster than nights over every span tested." if cet_all else "") )
    return p
MM_PARA = mm_paragraph()

def preston_text():
    """Headline and paragraph from preston_phenology_summary.json; method details from the 1873 scan."""
    f = preston_sum['composite_10sp_vs_jfm']
    slope, r = f['slope_days_per_c'], f['r']
    years = preston_sum['years']
    n_sp, n_rows = preston_sum['species_count'], len(preston_rows)
    assert years[0] == 1865 and years[-1] == 1873 and len(years) == 9
    assert n_sp == 14 and n_rows == 126
    assert -7.2 <= slope <= -6.9, 'headline says about seven days earlier per degree'
    assert -0.84 <= r <= -0.82, 'headline says r = \u22120.83'
    assert round(abs(slope)) == 7
    r_txt = f"{r:.2f}".replace('-', '\u2212')
    slope_txt = f"{abs(slope):.2f}"
    h2 = 'The 10-species spring index moved about seven days earlier for each extra degree, 1865\u201373'
    para = (
        f"Against the College January\u2013March mean the index, the average first-flowering day of ten early and mid-spring plants, moved {slope_txt} days earlier for each extra degree (r = {r_txt}) in the nine years 1865\u201373. "
        f"Rev. T. A. Preston published tables for 124 species in <em>MCNHS Report No. 18</em> (Christmas 1873, pp. 96\u2013166). "
        f"For each species he recorded the first flowering date in each of those years, with the mean temperature, mean daily rainfall and number of rainy days in the six weeks before flowering, and he printed nine-year averages of those figures (p. 96 and the tables from p. 105). "
        f"He wrote that each table involved more than 150,000 figures and the 124 tables nearly twenty million (p. 96). "
        f"We have now transcribed all 124 species; the section below looks at all of them."
    )
    return h2, para

def p124_text():
    S = P124_SUM; b = S['by_season']
    assert S['n_negative'] == 121 and S['n_sig_negative'] == 34 and S['n_sig_positive'] == 0
    neg = lambda v: f"{abs(v):.1f}"
    h2 = 'All 124 of Preston\u2019s plants: almost every one flowered earlier in warmer years, and the early flowers moved most'
    para = (
        f"For each species we compared its first-flowering date with the College mean temperature over the 60 days before its usual flowering date. "
        f"{S['n_negative']} of the {S['n_species']} species flowered earlier when that spell was warmer. "
        f"For {S['n_sig_negative']} the link is clear even in nine years (p < 0.05, where chance alone would give about six); none went the other way. "
        f"The typical plant flowered about {neg(S['median_sens'])} days earlier for each extra degree. "
        f"Plants that flower from January to March moved about {neg(b['jan_mar']['median'])} days per degree, April plants {neg(b['apr']['median'])}, May plants {neg(b['may']['median'])}, and June plants {neg(b['jun_on']['median'])}."
    )
    caveat = (
        "Nine years is a short run, so each plant\u2019s figure is rough (the explorer gives its 95% range), and all 124 plants share the same nine years, so they are not independent tests: a warm early spring such as 1869 or 1872 moves many of them at once. "
        f"Our transcription keeps every value as printed. {S['n_doubtful_values']} values are flagged as doubtful, {S['n_preston_queries']} dates carry Preston\u2019s own question mark, and his few misprints are recorded in the notes."
    )
    return h2, para, caveat
P124_H2, P124_PARA, P124_CAVEAT = p124_text()
PRESTON_H2, PRESTON_PARA = preston_text()
GH = 'https://github.com/TimDaw37/marlborough-weather/blob/main/'
SUMMARIES = 'articles/wanham_weather_1954_1978_summaries.md'
# Reading documents served as HTML on GitHub Pages (relative links from docs/).
SITE_HTML = {
    SUMMARIES: 'wanhm-summaries.html',
    'METHODS.md': 'methods.html',
    'DATA_DICTIONARY.md': 'data-dictionary.html',
    'CHANGELOG.md': 'changelog.html',
    'MODERN_DATA_AUDIT.md': 'modern-data-audit.html',
    'CEDA_MIDAS_00891_Marlborough_Bug_Report.md': 'ceda-bug-report.html',
    'VERIFY_SAMPLES.md': 'verify-samples.html',
    'README.md': 'readme.html',
    'WANHM_Weather_Records_Report.md': 'report.html',
    'marlborough_college_nhs_survey.md': 'mcnhs-survey.html',
    'PRE_PUBLISH_VERIFICATION.md': 'pre-publish-verification.html',
    'web/marlborough_160yr_climate_explorer.html': 'marlborough_160yr_climate_explorer.html',
}
SITE_TITLES = {
    SUMMARIES: 'WANHM year-by-year summaries, 1954–1978',
    'METHODS.md': 'Methods',
    'DATA_DICTIONARY.md': 'Data dictionary',
    'CHANGELOG.md': 'Changelog',
    'MODERN_DATA_AUDIT.md': 'Audit of the modern data, 1994–2025',
    'CEDA_MIDAS_00891_Marlborough_Bug_Report.md': 'CEDA MIDAS 00891 bug report',
    'VERIFY_SAMPLES.md': 'Verification samples',
    'README.md': 'About this archive',
    'WANHM_Weather_Records_Report.md': 'The full report',
    'marlborough_college_nhs_survey.md': 'Marlborough College Natural History Society survey',
    'PRE_PUBLISH_VERIFICATION.md': 'Pre-publication checks',
}

SITE_DESC = {
    SUMMARIES: 'Year-by-year summaries of the 25 Marlborough weather reports in the Wiltshire Archaeological and Natural History Magazine, 1954\u20131978, with links to the page scans.',
    'METHODS.md': 'How the Marlborough weather series is built: sources, series rules, trend views and how to reproduce every file.',
    'DATA_DICTIONARY.md': 'Every data file in A Wiltshire Weather Archive and what its columns mean.',
    'CHANGELOG.md': 'What has changed in A Wiltshire Weather Archive, and what is deliberately left out.',
    'MODERN_DATA_AUDIT.md': 'Audit of the 1994-2025 HadUK-Grid splice, the College instrument steps, and the flowering-date check.',
    'CEDA_MIDAS_00891_Marlborough_Bug_Report.md': 'Report of three rainfall ingestion defects in Met Office MIDAS station 00891 (Marlborough College), written for CEDA.',
    'VERIFY_SAMPLES.md': 'Spot checks of Marlborough values against the original sources.',
    'README.md': 'Overview of A Wiltshire Weather Archive: what is in it, how the series is built and how to reproduce it.',
    'WANHM_Weather_Records_Report.md': 'The full report: sources, methods, findings and caveats for the Marlborough weather archive.',
    'marlborough_college_nhs_survey.md': 'Survey of the Marlborough College Natural History Society reports, 1865\u20131883, used for Victorian weather and phenology.',
    'PRE_PUBLISH_VERIFICATION.md': 'Checklist and record of the checks made before the archive was published.',
}
INDEX_DESC = ('Marlborough, Wiltshire weather 1865\u20132025: the 25 WANHM weather reports (1954\u20131978) summarised with page scans, '
              'a 160-year temperature and rainfall series with trend views, and all data and scripts.')

def file_anchor(p, hashid=None):
    """href (and target) for a repository path, from a page in docs/."""
    if p in SITE_HTML:
        href = SITE_HTML[p]
    elif p == 'docs/index.html':
        href = 'index.html'
    elif p.startswith('docs/') and p.endswith('.html'):
        href = p.split('/', 1)[1]
    else:
        href = GH + p
        if hashid:
            href += '#' + str(hashid)
        return f'href="{href}" target="_blank" rel="noopener"'
    if hashid:
        href += '#' + str(hashid)
    return f'href="{href}"'

EN = '\u2013'
wan_years = []
_txt = open(os.path.join(BASE, SUMMARIES), encoding='utf-8').read()
for m in re.finditer(r'^## (\d{4})\s*\n\s*\n\*\*(.+?)\*\* \u2014 (.+?), WANHM Vol\. (\d+), (?:pp?)\. ([\d\u2013\-]+)\.?\s*\[Scan[^\]]*\]\((https://archive\.org/[^)]+)\)', _txt, re.M):
    wan_years.append(dict(year=int(m.group(1)), author=re.sub(r'\s*\(.*\)', '', m.group(3)), vol=m.group(4), pp=m.group(5), scan=m.group(6)))
assert len(wan_years) == 25, len(wan_years)
WAN_TABLE = ''.join(
    f'<tr><td><strong>{w["year"]}</strong></td><td>{w["author"]}</td><td>Vol. {w["vol"]}, {"pp" if EN in w["pp"] else "p"}. {w["pp"]}</td>'
    f'<td><a href="wanhm-summaries.html#y{w["year"]}">Summary</a></td>'
    f'<td><a href="{w["scan"]}" target="_blank" rel="noopener">Scan</a></td></tr>' for w in wan_years)
VOLS = sorted({int(w['vol']) for w in wan_years})

def public_files():
    try:
        out = subprocess.run(['git', 'ls-files', '--cached', '--others', '--exclude-standard'], cwd=BASE,
                             capture_output=True, text=True, check=True).stdout.split('\n')
        files = [f.strip() for f in out if f.strip()]
    except Exception as e:  # fallback: walk, leaving out ignored folders
        print('git not available, walking folders instead:', e)
        files = []
        for dp, dn, fn in os.walk(BASE):
            rel = os.path.relpath(dp, BASE).replace('\\', '/')
            if rel.startswith(('.git', 'data/private')) or rel.startswith('data/midas_') and rel.count('/') >= 1 and not rel.endswith('.csv'):
                dn[:] = []; continue
            for f in fn:
                files.append(f if rel == '.' else rel + '/' + f)
    skip = {'.gitignore', 'docs/.nojekyll'}
    return sorted({f for f in files if f not in skip and os.path.isfile(os.path.join(BASE, f))})

DESC = {
    SUMMARIES: 'Year-by-year summaries of the 25 reports, with scan links (start here)',
    'data/wanham_monthly_anomalies_1954_1978.csv': 'Monthly temperature, rainfall and sunshine symbols (\u22123 to +3) for 300 months',
    'data/wanham_annual_totals_1966_1978.csv': 'Annual temperature, rainfall and sunshine as printed, with printed averages',
    'data/wanham_prose_extremes_1954_1978.csv': 'Numbers and short labels taken from the reports (extremes and records); no report text',
    'data/wanham_weather_1954_1978.json': 'The WANHM tables as structured JSON (numeric; no narrative text)',
    'data/wanham_marlborough_deviations_1968_1977.csv': 'Annual deviations from the printed averages, 1968\u20131977',
    'data/wanham_marlborough_rainfall_1969_1976.csv': 'Annual rainfall 1969\u20131976 as printed in the 1976 report',
    'data/wanham_monthly_numeric_1976_1978.csv': 'Monthly figures printed in the 1976\u20131978 reports',
    'charts/fig1_wanham_monthly_heatmap_1954_1978.png': 'Heatmap of the monthly symbols, 1954\u20131978',
    'charts/fig2_wanham_validation_calibration.png': 'WANHM symbols checked against measured values',
    'data/validation_analysis_results.json': 'Statistics from the check of WANHM symbols against measurements',
    'README.md': 'Overview, key files and how to reproduce',
    'WANHM_Weather_Records_Report.md': 'The full report: sources, methods, findings and caveats',
    'METHODS.md': 'Methods in one place: sources, series rules, trend views, reproduction',
    'DATA_DICTIONARY.md': 'Every data file and its columns',
    'CHANGELOG.md': 'What changed and when',
    'MODERN_DATA_AUDIT.md': 'Audit of the 1994-2025 HadUK-Grid splice and the flowering-date check',
    'data/modern_data_audit.json': 'Verified figures from the modern-data and flowering-date audit',
    'VERIFY_SAMPLES.md': 'Spot checks of values against the original sources',
    'VERIFY_SAMPLES_auto.json': 'The same spot checks, machine-readable',
    'CEDA_MIDAS_00891_Marlborough_Bug_Report.md': 'Report of three rainfall ingestion defects in MIDAS station 00891',
    'marlborough_college_nhs_survey.md': 'Survey of the Marlborough College Natural History Society reports',
    'PRE_PUBLISH_VERIFICATION.md': 'Checklist and record of the checks made before publication',
    'LICENSE': 'MIT for code; CC BY 4.0 for our data and text; source licences noted',
    'CITATION.cff': 'How to cite this archive',
    'requirements.txt': 'Python packages used by the scripts',
    '.gitignore': 'Files kept out of the repository',
    'docs/.nojekyll': 'GitHub Pages setting',
    'docs/index.html': 'This page (served by GitHub Pages)',
    'docs/wanhm-summaries.html': 'On-site year-by-year summaries of the 25 WANHM reports',
    'docs/methods.html': 'On-site methods page',
    'docs/data-dictionary.html': 'On-site data dictionary',
    'docs/changelog.html': 'On-site changelog',
    'docs/modern-data-audit.html': 'On-site audit of the modern data, 1994-2025',
    'docs/charts/fig11_splice_and_phenology_audit.png': 'On-site copy of the splice and phenology audit chart',
    'docs/ceda-bug-report.html': 'On-site CEDA MIDAS 00891 bug report',
    'docs/verify-samples.html': 'On-site verification samples',
    'docs/readme.html': 'On-site README',
    'docs/report.html': 'On-site full report',
    'docs/mcnhs-survey.html': 'On-site MCNHS survey',
    'docs/pre-publish-verification.html': 'On-site pre-publication checklist',
    'docs/marlborough_160yr_climate_explorer.html': 'Copy of this page, also served on the site',
    'web/marlborough_160yr_climate_explorer.html': 'Copy of this page (in the repository)',
    'data/marlborough_master_1865_2025_annual.csv': 'Master annual series 1865\u20132025: temperature, rainfall, sources, HadCET and HadSEEP',
    'data/marlborough_college_1865_1993_annual.csv': 'College-only annual series 1865\u20131993 (before HadUK-Grid)',
    'data/marlborough_trends_summary.json': 'Linear trends, normals and method',
    'data/marlborough_trend_views.json': 'Five trend views: breakpoint years, segment means, hinge, CO2 R\u00b2, fitted curves',
    'data/haduk_grid_marlborough_1km_monthly_1961_2025.csv': 'Met Office HadUK-Grid monthly values for the College 1 km cell (OGL)',
    'data/haduk_grid_marlborough_1km_tasmax_tasmin_monthly_1884_2025.csv': 'Met Office HadUK-Grid monthly maximum and minimum for the College 1 km cell, 1884\u20132025 (OGL)',
    'data/marlborough_maxmin_annual_1865_2025.csv': 'Mean annual maximum and minimum temperature: College, HadUK-Grid cell and HadCET, 1865\u20132025',
    'data/marlborough_maxmin_summary.json': 'Maximum and minimum: offsets, the 1984 step, 30-year means and trends',
    'data/reference/hadcet_maxtemp_monthly_totals.txt': 'Met Office HadCET monthly mean daily maximum (OGL)',
    'data/reference/hadcet_mintemp_monthly_totals.txt': 'Met Office HadCET monthly mean daily minimum (OGL)',
    'data/haduk_college_overlap_stats.json': 'Offsets that join HadUK-Grid to the College record (overlap 1961\u20131993)',
    'data/lyneham_calibration_results.json': 'Calibration of RAF Lyneham against the College',
    'data/marlborough_college_1865_1883.json': 'Victorian MCNHS tables as structured JSON',
    'data/marlborough_college_1865_1883_annual.csv': 'Victorian annual values, 1865\u20131883',
    'data/marlborough_college_1865_1883_monthly.csv': 'Victorian monthly values, 1865\u20131883',
    'data/marlborough_college_1865_1883_validation.json': 'Internal checks on the Victorian tables',
    'data/marlborough_college_nhs_survey.json': 'Index of the MCNHS reports surveyed',
    'data/preston_phenology_1865_1873.csv': 'Preston flowering dates with matching College temperatures',
    'data/preston_phenology_summary.json': 'Preston phenology: species slopes and the spring composite',
    'data/preston_phenology_124_observations.csv': 'Preston 1873, all 124 species: one row per species-year, as printed, with page, scan link and flags',
    'data/preston_phenology_124_species.csv': 'Preston 1873, all 124 species: printed averages, modern names and temperature sensitivity',
    'data/preston_phenology_124_flags.csv': 'Preston 1873: every doubtful value, query mark and misprint note',
    'data/preston_phenology_124_summary.json': 'Preston 1873: headline figures for the 124-species section',
    'data/preston_phenology_124.xlsx': 'Preston 1873, all 124 species: workbook with README, observations, species, flags and dictionary',
    'data/reference/preston_1873_tables_transcription.txt': 'Our line-by-line transcription of Preston\u2019s 124 tables (data values only), the source for the files above',
    'docs/data/preston_phenology_124.xlsx': 'Download copy of the Preston workbook for the site',
    'docs/data/preston_phenology_124_observations.csv': 'Download copy for the site',
    'docs/data/preston_phenology_124_species.csv': 'Download copy for the site',
    'docs/data/preston_phenology_124_flags.csv': 'Download copy for the site',
    'scripts/preston124/leaf_map.json': 'Where each Preston table sits on the scan (leaf and offset)',
    'scripts/preston124/gbif_match.json': 'GBIF Backbone name matches for the 124 Latin names',
    'data/midas_marlborough_annual_1875_1996.csv': 'Annual values derived from MIDAS 00891',
    'data/midas_marlborough_monthly_1875_1996.csv': 'Monthly values derived from MIDAS 00891',
    'data/midas_master_analysis_results.json': 'Numbers behind the MIDAS 1960 rainfall defect',
    'data/midas_marlborough_rural_neighbour_annual.csv': 'College against six rural MIDAS neighbours, annual',
    'data/midas_marlborough_fixed_effects_rural_1921_1996.csv': 'College against the rural composite, 1921\u20131996',
    'data/midas_rural_neighbours_audit.json': 'Rural-neighbour audit results',
    'data/mwr_marlborough_1884_1885_monthly.csv': 'Met Office Monthly Weather Report values, 1884\u20131885',
    'data/mwr_marlborough_1905_1920_annual.csv': 'Met Office Monthly Weather Report annual values, 1905\u20131920',
    'data/reference/co2_annual_1865_2025.csv': 'Annual CO2: Law Dome ice core to 1958, NOAA Mauna Loa from 1959',
    'data/reference/hadcet_monthly.txt': 'Met Office HadCET monthly (OGL)',
    'data/reference/HadEWP_monthly_totals.txt': 'Met Office HadUKP England and Wales rainfall (OGL)',
    'data/reference/HadSEEP_monthly_totals.txt': 'Met Office HadUKP south-east England rainfall (OGL)',
    'data/reference/HadSWEP_monthly_totals.txt': 'Met Office HadUKP south-west England rainfall (OGL)',
    'data/reference/HadCEP_monthly_totals.txt': 'Met Office HadUKP central England rainfall (OGL)',
    'data/reference/ghcn_lyneham_UKE00102158.csv': 'NOAA GHCN daily data for RAF Lyneham (public NOAA data)',
    'data/reference/lyneham_monthly_1960_2026.csv': 'Monthly Lyneham series derived from GHCN',
    'data/reference_midas_meta/rain_station-metadata.csv': 'MIDAS Open rainfall station metadata (OGL)',
    'data/reference_midas_meta/temp_station-metadata.csv': 'MIDAS Open temperature station metadata (OGL)',
    'charts/fig5_marlborough_1865_2025.png': 'Annual temperature and rainfall, 1865\u20132025: College to 1993, HadUK-Grid 1 km cell from 1994',
    'charts/fig6_preston_phenology_1865_1873.png': 'Preston flowering dates against temperature',
    'charts/fig7_rural_uhi_homogenization_1921_1996.png': 'College against the rural composite',
    'charts/fig8_marlborough_warming_rates.png': 'Warming rates for several periods',
    'charts/fig9_marlborough_trend_views.png': 'Five trend views, each compared with HadCET',
    'charts/fig10_marlborough_max_min.png': 'Days and nights: mean daily maximum and minimum, 1865\u20132025',
    'charts/fig11_splice_and_phenology_audit.png': 'Audit chart: 1994 splice against HadCET, and flowering-date warming',
}

SCRIPT_DESC = {
    'scripts/archival_extraction/audit_extensions_1_2_3.py': 'Checks the Rainfall Rescue, MIDAS and Monthly Weather Report extensions (needs the raw MIDAS files)',
    'scripts/archival_extraction/check_ia_mcnhs_and_fetch_preston.py': 'Lists the MCNHS volumes on the Internet Archive and fetches the Preston pages',
    'scripts/archival_extraction/check_ia_remaining_years.py': 'Checks Internet Archive file lists for the remaining MCNHS volumes',
    'scripts/archival_extraction/download_mwr_1884_1920.py': 'Downloads Monthly Weather Report page images, 1884\u20131920, from the Met Office library',
    'scripts/archival_extraction/extract_mwr_1917_1918_and_1884_1886.py': 'Helper: renders Monthly Weather Report pages for 1884\u201386 and 1917\u201318 for transcription',
    'scripts/archival_extraction/extract_mwr_annual_batch1.py': 'Helper: renders MWR annual-summary pages for transcription (batch 1)',
    'scripts/archival_extraction/extract_mwr_annual_batch2.py': 'Helper: renders MWR annual-summary pages for transcription (batch 2)',
    'scripts/archival_extraction/find_mwr_marlborough_pages.py': 'Helper: thumbnails to find the Marlborough page in each MWR annual summary',
    'scripts/archival_extraction/map_preston_and_ia_search.py': 'Maps Preston\u2019s pages in the MCNHS report and searches the Internet Archive text',
    'scripts/archival_extraction/probe_ia_mcnhs_contents.py': 'Probes the contents of the MCNHS volumes on the Internet Archive',
    'scripts/analyze_preston_phenology.py': 'Preston\u2019s flowering dates against College temperature: builds the phenology CSV and summary',
    'scripts/analyze_rural_neighbours.py': 'Six rural MIDAS neighbours: fixed-effects comparison with the College (needs the raw MIDAS files)',
    'scripts/audit_midas_rain_forensic.py': 'Compares MIDAS rainfall with the Ten-Year Sheets month by month (finds the three defects)',
    'scripts/audit_mildenhall_calibration.py': 'Calibrates the Marlborough\u2013Mildenhall gauge against the College (ratio 1.0476)',
    'scripts/build_datasets.py': 'Builds the WANHM datasets from the transcribed reports (those inputs are held locally, not in the repository)',
    'scripts/fetch_reference_hadobs.py': 'Downloads the Met Office HadCET and HadUKP reference series',
    'scripts/generate_charts.py': 'Draws figures 1 and 2 (WANHM heatmap and validation)',
    'scripts/plot_fig6_preston_phenology.py': 'Draws figure 6 (Preston phenology)',
    'scripts/plot_fig7_rural_uhi.py': 'Draws figure 7 (College against the rural composite)',
    'scripts/plot_fig11_splice_and_phenology_audit.py': 'Draws figure 11 (1994 splice against HadCET, and flowering-date warming)',
    'scripts/validate_datasets.py': 'Consistency checks across the data files and summaries',
    'scripts/build_interactive_web_explorer.py': 'Builds this page (docs/index.html and web/)',
}

def py_desc(p):
    try:
        d = ast.get_docstring(ast.parse(open(os.path.join(BASE, p), encoding='utf-8').read()))
        if d:
            first = ' '.join(d.strip().split('\n\n')[0].split())
            first = re.sub(r'^[\w./]+\.py\s*[\u2014\-:]+\s*', '', first)
            return (first[:150] + '\u2026') if len(first) > 150 else first
    except Exception:
        pass
    return 'Script'

def desc_of(p):
    if p in DESC: return DESC[p]
    if p.startswith('data/reference/rainfall_rescue/'): return 'Rainfall Rescue transcription (CC BY 4.0), Ten-Year Sheet'
    if p.startswith('data/reference_midas_meta/capabilities/'): return 'MIDAS Open capability file for one station (OGL)'
    if p in SCRIPT_DESC: return SCRIPT_DESC[p]
    if p.endswith('.py'): return py_desc(p)
    return ''

def group_of(p):
    n = os.path.basename(p)
    if p.startswith('articles/') or n.startswith('wanham') or p in ('charts/fig1_wanham_monthly_heatmap_1954_1978.png', 'charts/fig2_wanham_validation_calibration.png', 'data/validation_analysis_results.json'): return 'wan'
    if p in ('LICENSE', 'CITATION.cff'): return 'lic'
    if p.endswith('.md') and '/' not in p or p == 'VERIFY_SAMPLES_auto.json': return 'doc'
    if p.startswith('charts/'): return 'chart'
    if p.startswith('scripts/'): return 'script'
    if p.startswith('data/reference/rainfall_rescue/'): return 'rr'
    if p.startswith('data/reference_midas_meta/'): return 'meta'
    if p.startswith('data/reference/'): return 'ref'
    if p.startswith(('docs/', 'web/')) or p in ('requirements.txt', '.gitignore'): return 'site'
    if n.startswith(('marlborough_master', 'marlborough_college_1865_1993', 'marlborough_trend', 'haduk_', 'lyneham_', 'modern_data_audit')): return 'series'
    if n.startswith(('marlborough_college_1865_1883', 'marlborough_college_nhs', 'preston_')): return 'vic'
    if n.startswith(('midas_', 'mwr_')): return 'midas'
    return 'other'

GROUPS = [
    ('wan', 'WANHM weather reports, 1954\u20131978 (key source)', 'Summaries, data tables and charts for the 25 annual reports.', False),
    ('doc', 'Reports, methods and documentation', '', False),
    ('lic', 'Licence and citation', '', False),
    ('series', 'The Marlborough series, 1865\u20132025, and trends', 'The assembled annual series, trend results and the HadUK-Grid join.', False),
    ('chart', 'Charts', 'Static figures (PNG).', False),
    ('vic', 'Victorian records and Preston\u2019s phenology (1865\u20131883)', '', False),
    ('midas', 'MIDAS, Monthly Weather Reports and rural neighbours', 'Derived tables only. The raw MIDAS daily files are not redistributed; the downloaders fetch them.', False),
    ('script', 'Scripts', 'Everything needed to rebuild the derived files. Downloaders fetch from CEDA, the Internet Archive and Rainfall Rescue themselves.', False),
    ('ref', 'Reference data (third-party, open-licensed)', 'Met Office HadCET and HadUKP (OGL v3), NOAA GHCN Lyneham, annual CO2 (Law Dome and NOAA Mauna Loa).', False),
    ('rr', 'Rainfall Rescue transcriptions (CC BY 4.0)', 'Hawkins et al. (2022), Marlborough College and Marlborough Mildenhall Ten-Year Sheets.', False),
    ('meta', 'MIDAS Open station metadata (OGL v3)', 'Station lists and per-station capability files used to choose the rural neighbours.', False),
    ('site', 'This page and site files', '', False),
    ('other', 'Other files', '', False),
]

def _sz(n):
    return f'{n/1024:.0f} KB' if n < 1024 * 1024 else f'{n/1048576:.1f} MB'

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reading_pages import write_reading_pages, add_blank_targets, site_meta, tidy_text
write_reading_pages(BASE, SITE_HTML, SITE_TITLES, wan_years, GH, SITE_DESC)
_files = public_files()
_by = {}
for p in _files:
    _by.setdefault(group_of(p), []).append(p)
_parts = []
for key, title, intro, openit in GROUPS:
    fl = _by.get(key, [])
    if not fl: continue
    items = ''.join(
        f'<li><a {file_anchor(p)}>{SITE_TITLES.get(p) or p}</a> <span class="sz">{_sz(os.path.getsize(os.path.join(BASE, p)))}</span>'
        + (f' \u2014 {desc_of(p)}' if desc_of(p) else '') + '</li>' for p in fl)
    _parts.append(f'<details class="cg"{" open" if openit else ""}><summary><strong>{title}</strong> <span class="sz">{len(fl)} file{"s" if len(fl)!=1 else ""}</span></summary>'
                  + (f'<p class="cg-intro">{intro}</p>' if intro else '') + f'<ul>{items}</ul></details>')
CONTENTS_HTML = (
    '<details class="all-files"><summary>Show every public file</summary>\n'
    + '\n'.join(_parts)
    + '\n</details>'
)
N_FILES = len(_files)
N_BYTES = sum(os.path.getsize(os.path.join(BASE, p)) for p in _files)

HTML = r"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>A Wiltshire Weather Archive</title>
__SITE_META__
<style>
  :root {
    --bg: #faf8f4;
    --surface: #ffffff;
    --ink: #1b2430;
    --muted: #3f4a5a;
    --border: #e2dcd2;
    --navy: #1b4965;
    --plum: #7b2cbf;
    --teal: #0a9396;
    --amber: #ca6702;
    --crimson: #9b2226;
    --sage: #2d6a4f;
  }
  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  html, body { overflow-x: clip; max-width: 100%; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    line-height: 1.55;
  }
  a { color: var(--navy); text-underline-offset: 0.14em; }
  a:hover { color: #123347; }
  header {
    background: linear-gradient(135deg, #16384f 0%, #1b4965 55%, #245f73 100%);
    color: #fff;
    padding: 2.2rem 1.5rem 1.8rem;
    border-bottom: 4px solid var(--amber);
  }
  .wrap { max-width: 1200px; margin: 0 auto; }
  header .kicker {
    text-transform: uppercase;
    letter-spacing: 0.12em;
    font-size: 0.76rem;
    color: #f4d58d;
    font-weight: 700;
    margin-bottom: 0.45rem;
  }
  header h1 {
    font-family: Georgia, "Times New Roman", serif;
    font-size: clamp(1.6rem, 3vw, 2.35rem);
    margin: 0 0 0.6rem;
    font-weight: 700;
    line-height: 1.2;
  }
  header p.subtitle {
    max-width: 880px;
    margin: 0;
    color: #dbe8f0;
    font-size: 0.98rem;
  }
  .kpi-strip {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(195px, 1fr));
    gap: 0.85rem;
    margin: -1.1rem auto 1.4rem;
    padding: 0 1.5rem;
    max-width: 1200px;
  }
  .kpi {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 0.9rem 1rem;
    box-shadow: 0 4px 14px rgba(27,36,48,0.06);
  }
  .kpi .lbl { font-size: 0.73rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); font-weight: 600; }
  .kpi .val { font-size: 1.22rem; font-weight: 800; color: var(--navy); margin: 0.15rem 0; font-variant-numeric: tabular-nums; line-height: 1.2; }
  .kpi .sub { font-size: 0.78rem; color: var(--muted); }
  nav.tabs {
    max-width: 1200px;
    margin: 0 auto 1.2rem;
    padding: 0 1.5rem;
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    border-bottom: 1px solid var(--border);
  }
  nav.tabs button {
    background: transparent;
    border: none;
    border-bottom: 3px solid transparent;
    padding: 0.7rem 1.05rem;
    font-size: 0.92rem;
    font-weight: 600;
    color: var(--muted);
    cursor: pointer;
    transition: all 0.15s;
  }
  nav.tabs button:hover { color: var(--navy); }
  nav.tabs button.active {
    color: var(--navy);
    border-bottom-color: var(--amber);
    background: rgba(255,255,255,0.65);
  }
  main { max-width: 1200px; margin: 0 auto 3rem; padding: 0 1.5rem; }
  section.panel { display: none; }
  section.panel.active { display: block; }
  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 1.25rem 1.4rem;
    margin-bottom: 1.2rem;
    box-shadow: 0 2px 8px rgba(27,36,48,0.04);
  }
  .card h2 {
    font-family: Georgia, serif;
    font-size: 1.25rem;
    margin: 0 0 0.35rem;
    color: var(--navy);
  }
  .card p.desc { margin: 0 0 1rem; color: var(--muted); font-size: 0.9rem; }
  .controls {
    display: flex;
    flex-wrap: wrap;
    gap: 0.6rem;
    align-items: center;
    margin-bottom: 1rem;
    padding: 0.7rem 0.9rem;
    background: #f5f2ec;
    border-radius: 8px;
    font-size: 0.85rem;
  }
  .controls button.pill {
    border: 1px solid #cfc6b8;
    background: #fff;
    color: var(--ink);
    border-radius: 999px;
    padding: 0.32rem 0.75rem;
    font-size: 0.8rem;
    font-weight: 600;
    cursor: pointer;
  }
  .controls button.pill.active, .controls button.pill:hover {
    background: var(--navy);
    color: #fff;
    border-color: var(--navy);
  }
  .controls label { display: inline-flex; align-items: center; gap: 0.35rem; font-weight: 600; color: var(--ink); }
  .controls select, .controls input[type="number"] {
    padding: 0.28rem 0.45rem;
    border: 1px solid #cfc6b8;
    border-radius: 6px;
    font-size: 0.83rem;
    background: #fff;
  }
  .live-stats {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
    gap: 0.65rem;
    margin-bottom: 1rem;
  }
  .stat-box {
    background: #f8f6f2;
    border-left: 3px solid var(--navy);
    padding: 0.55rem 0.75rem;
    border-radius: 4px;
  }
  .stat-box .s-lbl { font-size: 0.72rem; text-transform: uppercase; color: var(--muted); font-weight: 600; }
  .stat-box .s-val { font-size: 1.08rem; font-weight: 800; font-variant-numeric: tabular-nums; }
  svg.chart { width: 100%; height: auto; display: block; overflow: visible; }
  .tooltip {
    position: fixed;
    pointer-events: none;
    background: rgba(20, 32, 46, 0.95);
    color: #fff;
    padding: 0.65rem 0.85rem;
    border-radius: 8px;
    font-size: 0.8rem;
    max-width: 310px;
    box-shadow: 0 6px 20px rgba(0,0,0,0.25);
    opacity: 0;
    transition: opacity 0.1s;
    z-index: 999;
    line-height: 1.45;
  }
  .legend-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.95rem;
    font-size: 0.78rem;
    color: var(--muted);
    margin-top: 0.55rem;
  }
  .legend-item { display: inline-flex; align-items: center; gap: 0.35rem; }
  .lsw { display: inline-block; width: 22px; height: 0; border-top: 3px solid #888; flex: none; }
  .table-wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; max-width: 100%; margin: 0.4rem 0; }
  .tv-cmp, #tvCmp { max-width: 100%; min-width: 0; }
  .swatch { width: 11px; height: 11px; border-radius: 2px; display: inline-block; }
  /* Heatmap */
  .hm-grid { overflow-x: auto; }
  table.hm { border-collapse: collapse; width: 100%; min-width: 680px; font-size: 0.78rem; }
  table.hm th { padding: 0.35rem 0.3rem; color: var(--muted); font-weight: 700; text-align: center; }
  table.hm td.yr { font-weight: 700; color: var(--navy); padding: 0.25rem 0.45rem; white-space: nowrap; }
  /* keep the Year column in view when the table is scrolled sideways (phones) */
  table.hm th:first-child, table.hm td.yr { position: sticky; left: 0; background: #fff; z-index: 2; box-shadow: 1px 0 0 var(--border); }
  table.hm th:first-child { z-index: 3; }
  table.hm td.cell {
    text-align: center;
    padding: 0.3rem 0.15rem;
    border: 1px solid #fff;
    cursor: pointer;
    font-weight: 700;
    border-radius: 3px;
  }
  table.hm td.cell:hover { outline: 2px solid var(--ink); z-index: 2; position: relative; }
  .detail-box {
    margin-top: 1rem;
    background: #f5f2ec;
    border-left: 4px solid var(--amber);
    padding: 0.9rem 1.1rem;
    border-radius: 6px;
    font-size: 0.88rem;
  }
  .detail-box h3 { margin: 0 0 0.35rem; font-family: Georgia, serif; color: var(--navy); font-size: 1.05rem; }
  /* Tables */
  table.data { width: 100%; border-collapse: collapse; font-size: 0.83rem; }
  table.data th, table.data td { padding: 0.5rem 0.65rem; border-bottom: 1px solid var(--border); text-align: left; }
  table.data th { background: #f5f2ec; color: var(--navy); font-weight: 700; }
  table.data tr:hover td { background: #faf8f3; }
  .num { text-align: right !important; font-variant-numeric: tabular-nums; }
  .badge { display: inline-block; padding: 0.12rem 0.45rem; border-radius: 4px; font-size: 0.73rem; font-weight: 700; }
  .b-red { background: #fde8e8; color: #9b2226; }
  .b-green { background: #e3f5ec; color: #2d6a4f; }
  .dl-row { display: flex; flex-wrap: wrap; gap: 0.7rem; margin-top: 0.7rem; }
  .btn-dl {
    background: var(--navy);
    color: #fff;
    border: none;
    padding: 0.55rem 1rem;
    border-radius: 7px;
    font-size: 0.84rem;
    font-weight: 600;
    cursor: pointer;
  }
  .btn-dl:hover { background: #123347; }
  a.btn-dl { display: inline-block; text-decoration: none; }
  .btn-dl.alt { background: #fff; color: var(--navy); border: 1.5px solid var(--navy); }
  .btn-dl.alt:hover { background: #eef3f6; }
  #tblPreston td:nth-child(2) { white-space: nowrap; }
  .p124-wrap { max-height: 34rem; overflow: auto; border: 1px solid var(--border); border-radius: 8px; }
  table.p124 th { position: sticky; top: 0; cursor: pointer; white-space: nowrap; z-index: 1; }
  table.p124 th[aria-sort="ascending"]::after { content: " \25B2"; font-size: 0.7em; }
  table.p124 th[aria-sort="descending"]::after { content: " \25BC"; font-size: 0.7em; }
  table.p124 td { vertical-align: top; }
  table.p124 tbody tr { cursor: pointer; }
  table.p124 tr.sel td { background: #fff4dc; }
  table.p124 .lat { display: block; font-style: italic; color: var(--muted); font-size: 0.92em; }
  table.p124 .bar { display: inline-block; height: 0.55rem; background: #1b4965; border-radius: 2px; vertical-align: middle; margin-left: 0.3rem; }
  table.p124 .bar.ns { background: #9fb3c3; }
  .p124-controls input[type=search] { font: inherit; padding: 0.35rem 0.5rem; border: 1px solid var(--border); border-radius: 6px; width: 15rem; max-width: 100%; }
  @media (max-width: 700px) {
    table.p124 .hide-sm { display: none; }
    .p124-controls label { display: block; width: 100%; }
    .p124-controls input[type=search] { width: 100%; }
    #prestonGrid { display: block !important; }
    #p124detail .controls label { display: block; width: 100%; }
    #spSelect { width: 100%; max-width: 100%; }
    #tblPreston .hide-sm { display: none; }
  }
  #spSelect { max-width: 100%; }
  footer {
    text-align: center;
    color: var(--muted);
    font-size: 0.8rem;
    padding: 1.5rem 1rem 2.5rem;
    border-top: 1px solid var(--border);
  }

  /* Hero and contents */
  header.hero { padding: 2.6rem 1.5rem 2.2rem; }
  header.hero h1 { font-size: clamp(1.9rem, 4vw, 2.9rem); margin-bottom: 0.35rem; }
  header.hero p.subtitle {
    font-family: Georgia, "Times New Roman", serif;
    font-size: clamp(1.2rem, 2.2vw, 1.65rem);
    color: #f4d58d;
    margin: 0 0 1.15rem;
    font-weight: 400;
    line-height: 1.3;
  }
  header.hero p.lead {
    max-width: 46rem;
    margin: 0 0 1rem;
    color: #eaf2f7;
    font-size: 1.05rem;
    font-weight: 400;
    font-style: normal;
    font-family: inherit;
    line-height: 1.6;
  }
  .hero-actions { display: flex; flex-wrap: nowrap; gap: 0.55rem; }
  a.btn-hero { display: inline-block; padding: 0.62rem 1.05rem; border-radius: 8px; font-weight: 700; font-size: 0.92rem; text-decoration: none; background: #f4d58d; color: #16384f; border: 2px solid #f4d58d; white-space: nowrap; }
  a.btn-hero:hover { background: #fff; border-color: #fff; color: #16384f; }
  a.btn-hero.alt { background: transparent; color: #fff; border-color: rgba(255,255,255,0.6); }
  a.btn-hero.alt:hover { background: rgba(255,255,255,0.14); color: #fff; }
  nav.site-nav {
    position: sticky;
    top: 0;
    z-index: 40;
    background: rgba(250,248,244,0.96);
    border-bottom: 1px solid var(--border);
    backdrop-filter: blur(8px);
  }
  nav.site-nav .nav-inner {
    max-width: 1120px;
    margin: 0 auto;
    padding: 0.4rem 1.5rem;
    display: flex;
    gap: 0.35rem;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
  }
  nav.site-nav a {
    flex: none;
    color: var(--navy);
    text-decoration: none;
    font-size: 0.8rem;
    font-weight: 700;
    padding: 0.38rem 0.7rem;
    border-radius: 999px;
    border: 1px solid transparent;
  }
  nav.site-nav a:hover, nav.site-nav a:focus { background: #fff; border-color: var(--border); }
  nav.site-nav a.companion { border-color: var(--border); background: #fff; }
  .to-top {
    position: fixed;
    right: 0.9rem;
    bottom: 0.9rem;
    z-index: 45;
    display: none;
    background: var(--navy);
    color: #fff;
    text-decoration: none;
    font-size: 0.78rem;
    font-weight: 700;
    padding: 0.45rem 0.7rem;
    border-radius: 999px;
    box-shadow: 0 4px 14px rgba(27,36,48,0.18);
  }
  .to-top.show { display: inline-block; }
  .to-top:hover { color: #fff; background: #123347; }
  .tabs-label { max-width: 1200px; margin: 0 auto 0.3rem; padding: 0 1.5rem; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); font-weight: 700; }
  .kpi-strip.inner { margin: 0 0 1.2rem; padding: 0; }
  .contents { max-width: 1200px; margin: 0 auto 2.5rem; padding: 0 1.5rem; }
  .contents h2 { font-family: Georgia, serif; color: var(--navy); margin: 0 0 0.3rem; }
  details.cg { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 0.7rem 1.1rem; margin-bottom: 0.7rem; }
  details.cg summary { cursor: pointer; color: var(--navy); }
  details.cg ul { margin: 0.5rem 0 0.2rem; padding-left: 1.1rem; font-size: 0.86rem; }
  details.cg li { margin: 0.18rem 0; }
  details.cg li a { word-break: break-word; display: inline-block; padding: 0.28rem 0; }
  details.all-files { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 0.8rem 1.1rem; }
  details.all-files > summary { cursor: pointer; color: var(--navy); font-weight: 700; }
  details.all-files details.cg { margin-top: 0.7rem; }
  .cg-intro { margin: 0.4rem 0 0; color: var(--muted); font-size: 0.86rem; }
  .sz { color: var(--muted); font-size: 0.76rem; font-weight: 400; }
  .tv-wrap { display: grid; grid-template-columns: 1fr; gap: 1rem; margin-top: 0.8rem; }
  .tv-wrap.with-sc { grid-template-columns: 1.5fr 1fr; align-items: start; }
  #tvNote p { margin: 0.35rem 0; }
  #tvNote .lim { color: #6b4a10; }
  details.tv-cmp { margin-top: 0.8rem; font-size: 0.86rem; }
  details.tv-cmp summary { cursor: pointer; font-weight: 700; color: var(--navy); }
  .companion-callout {
    border-color: #d4b15a;
    background: linear-gradient(180deg, #fffaf0 0%, #ffffff 72%);
    box-shadow: 0 6px 18px rgba(27,73,101,0.08);
  }
  .companion-callout .kicker {
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-size: 0.72rem;
    color: var(--amber);
    font-weight: 700;
    margin: 0 0 0.35rem;
  }
  .companion-callout h2 { margin-top: 0; }

  /* Layout polish */
  .wrap, .kpi-strip, nav.tabs, main, .contents, footer .wrap { max-width: 1120px; }
  header.hero { padding: 1.25rem 1.5rem 1.2rem; }
  #series, #rainfall, #spring, #preston124, #phenology-companion, #wanham-years, #modern-audit, #contents, #sources { scroll-margin-top: 3.4rem; }
  #series h2 { margin-bottom: 0.2rem; }
  #series p.desc { margin-bottom: 0.7rem; }
  #series .controls { padding: 0.5rem 0.7rem; margin-bottom: 0.7rem; }
  #series .live-stats { margin-bottom: 0.55rem; }
  details.chart-more { margin: 0 0 0.7rem; }
  details.chart-more summary { cursor: pointer; font-weight: 700; color: var(--navy); font-size: 0.86rem; }
  details.chart-more .controls { margin-top: 0.45rem; }
  .period-row { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-bottom: 0.55rem; }
  @media (min-width: 1100px) {
    .kpi-strip { grid-template-columns: repeat(6, minmax(0, 1fr)); }
  }
  .kpi-strip { margin: 0.85rem auto 0; position: relative; z-index: 2; }
  .kpi-strip.inner { margin: 0 0 1.15rem; padding: 0; }
  main { margin-top: 1.25rem; }
  .chart-frame {
    background: #fff;
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 0.35rem 0.15rem 0.15rem;
    margin: 0.15rem 0 0.2rem;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    max-width: 100%;
  }
  .chart-frame.scrollable { position: relative; }
  .scroll-cue {
    display: none;
    margin: 0.15rem 0 0.35rem;
    color: var(--muted);
    font-size: 0.75rem;
    font-weight: 600;
  }
  svg.chart { max-width: 100%; height: auto; }
  #svgPrestonMain { width: 100%; height: auto; }
  #spring .chart-frame { overflow-x: visible; }
  @media (max-width: 700px) {
    #svgMaxMin { min-width: 680px; }
    .scroll-cue { display: block; }
    .scroll-cue.chart-fit { display: none; }
  }
  .tabs-label { max-width: 1120px; margin: 1.6rem auto 0.25rem; padding: 0 1.5rem; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); font-weight: 700; }
  .contents { max-width: 1120px; margin: 0 auto 2.5rem; padding: 0 1.5rem; }
  .contents h2 { font-family: Georgia, serif; color: var(--navy); margin: 0 0 0.3rem; }
  .contents > p.desc { margin: 0 0 1rem; color: var(--muted); font-size: 0.9rem; }
  footer { text-align: left; }
  footer .wrap { margin: 0 auto; max-width: 1120px; }
  .hm-grid { -webkit-overflow-scrolling: touch; }
  table.data { font-variant-numeric: tabular-nums; }
  .lightbox {
    display: none;
    position: fixed;
    inset: 0;
    z-index: 80;
    background: rgba(16, 28, 40, 0.88);
    align-items: center;
    justify-content: center;
    padding: 1.2rem;
    cursor: zoom-out;
  }
  .lightbox.open { display: flex; }
  .lightbox img {
    max-width: min(96vw, 1400px);
    max-height: 92vh;
    width: auto;
    height: auto;
    border-radius: 6px;
    box-shadow: 0 12px 40px rgba(0,0,0,0.35);
    background: #fff;
    cursor: zoom-out;
  }
  img.zoomable { cursor: zoom-in; }
  .zoom-hint { display: block; margin-top: 0.35rem; color: var(--muted); font-size: 0.8rem; }
  @media (max-width: 700px) {
    header.hero { padding: 1.05rem 1.1rem 1.1rem; }
    header.hero h1 { font-size: 1.55rem; }
    header.hero p.subtitle { font-size: 1.05rem; margin-bottom: 0.65rem; }
    header.hero p.lead { font-size: 0.98rem; max-width: none; }
    .hero-actions { flex-wrap: wrap; gap: 0.4rem; }
    a.btn-hero { padding: 0.45rem 0.75rem; font-size: 0.82rem; white-space: normal; }
    nav.site-nav .nav-inner { padding: 0.35rem 1.1rem; }
    .kpi-strip { margin: 0.7rem auto 0; padding: 0 1.1rem; grid-template-columns: 1fr 1fr; gap: 0.55rem; }
    .kpi { padding: 0.7rem 0.75rem; }
    .kpi .val { font-size: 1.15rem; }
    main, .contents, nav.tabs, .tabs-label, footer .wrap { padding-left: 1.1rem; padding-right: 1.1rem; }
    main { margin-top: 0.9rem; }
    .card { padding: 1rem 0.95rem; }
    .controls { font-size: 0.8rem; padding: 0.55rem 0.6rem; }
    .controls button.pill { padding: 0.26rem 0.58rem; font-size: 0.74rem; }
    .live-stats { grid-template-columns: 1fr 1fr; }
    .tv-wrap.with-sc { grid-template-columns: 1fr; }
    .legend-row { font-size: 0.72rem; gap: 0.45rem 0.7rem; }
    .controls label.tv-label { display: flex; flex-direction: column; align-items: stretch; gap: 0.2rem; width: 100%; }
    .controls label.tv-label select { width: 100%; max-width: 100%; }
    table.data { font-size: 0.78rem; }
    table.data th, table.data td { padding: 0.4rem 0.45rem; }
    #prestonGrid { display: block !important; }
    #prestonGrid svg { margin-bottom: 0.8rem; }
    .tabs-label { margin-top: 1.2rem; }
    footer { padding: 1.2rem 0 2rem; }
    .hm-grid { position: relative; }
  }
  @media (min-width: 701px) {
    details.chart-more > summary { display: none; }
  }
</style>
</head>
<body>
<header class="hero" id="top">
  <div class="wrap">
    <h1>A Wiltshire Weather Archive</h1>
    <p class="subtitle">Marlborough, 1865–__LAST__</p>
    <p class="lead">This archive brings together Marlborough’s weather from 1865 to __LAST__, including the 25 WANHM annual reports of 1954–1978. Over the full record the annual mean warmed by about 0.10 °C per decade, and Preston’s 1865–73 spring flowers moved about seven days earlier for each extra degree.</p>
    <div class="hero-actions">
      <a class="btn-hero" href="wanhm-summaries.html">Year-by-year summaries</a>
      <a class="btn-hero alt" href="#series">Temperature</a>
      <a class="btn-hero alt" href="#spring">Spring flowering</a>
      <a class="btn-hero alt" href="modern-data-audit.html">Modern data audit</a>
    </div>
  </div>
</header>

<nav class="site-nav" aria-label="Archive sections">
  <div class="nav-inner">
    <a href="#series">Temperature</a>
    <a href="#rainfall">Rainfall</a>
    <a href="#spring">Flowering</a>
    <a href="#wanham-years" data-tab="wanham">Archive reports</a>
    <a href="#modern-audit">Modern data</a>
    <a href="#contents">Downloads</a>
    <a class="companion" href="https://timdaw37.github.io/marlborough-phenology/">Phenology</a>
  </div>
</nav>

<div class="kpi-strip">
__KPI_HTML__
</div>

<main>
  <!-- 160-year series: visible on first load, not behind a tab -->
  <section id="tab-explorer" class="series">
    <div class="card" id="series">
      <h2>Marlborough annual temperature, 1865–__LAST__</h2>
      <p class="desc">Hover or tap a point for its source and value. Choose a period, or a trend view (the default is the smooth curve and 30-year mean). Years from 1994 are the Met Office HadUK-Grid 1 km cell at the College, adjusted by a small offset, not readings from a College thermometer. The College record has a site step from 1984 and a maximum-temperature step in 1990–93. See the <a href="modern-data-audit.html">modern data audit</a>.</p>
      <div class="period-row controls">
        <button class="pill active" data-range="1865,__LAST__">All years</button>
        <button class="pill" data-range="1865,1885">Victorian</button>
        <button class="pill" data-range="1905,1920">1905–1920</button>
        <button class="pill" data-range="1954,1978">WANHM</button>
        <button class="pill" data-range="1994,__LAST__">1994–__LAST__</button>
      </div>
      <details class="chart-more">
        <summary>More chart options</summary>
        <div class="controls">
        <label>From <input id="yrStart" type="number" min="1865" max="__LASTM1__" value="1865" style="width:68px"></label>
        <label>To <input id="yrEnd" type="number" min="1866" max="__LAST__" value="__LAST__" style="width:68px"></label>
        <label><input id="chkWmo30" type="checkbox" checked> 30-Yr WMO Normal</label>
        <label><input id="chkHadCET" type="checkbox" checked> HadCET (shifted by the mean difference)</label>
        <label class="tv-label">Trend view
          <select id="trendView">
            <option value="linear">a. Single straight line</option>
            <option value="smooth" selected>b. Smooth curve (LOESS, 30-year mean)</option>
            <option value="steps">c. Step changes (flat segments)</option>
            <option value="hinge">d. Hinge (two lines, one bend)</option>
            <option value="co2">e. CO₂ overlay (R²)</option>
            <option value="none">None</option>
          </select>
        </label>
        <label><input id="chkTvCet" type="checkbox"> Same view for HadCET</label>
        </div>
      </details>
      <div class="live-stats" id="liveStats"></div>
      <div class="chart-frame"><svg id="svgTemp" class="chart" viewBox="0 0 1120 330" role="img" aria-label="Marlborough annual mean temperature, 1865 to __LAST__"></svg></div>
      <div class="legend-row" id="legendTemp" aria-label="Chart key"></div>
      <div class="tv-wrap" id="tvWrap">
        <div id="tvNote" class="detail-box"></div>
        <svg id="svgCo2Sc" class="chart" viewBox="0 0 360 270" style="display:none"></svg>
      </div>
      <details class="tv-cmp"><summary>How well does each view fit the same data?</summary><div id="tvCmp"></div></details>
    </div>
    <div class="card" id="daynight">
      <h2>Days and nights: mean daily maximum and minimum, 1865–__LAST__</h2>
      <p class="desc">__MM_PARA__</p>
      <div class="controls">
        <label><input type="checkbox" id="chkMmCet"> Add central England (HadCET) as a national check</label>
        <label><input type="checkbox" id="chkMmPre"> Remove the 1984 site-move step from the College series</label>
      </div>
      <p class="scroll-cue">Swipe sideways to see the full chart</p>
      <div class="chart-frame"><svg id="svgMaxMin" class="chart" viewBox="0 0 1120 480" role="img" aria-label="Marlborough mean daily maximum and minimum temperature, 1865 to __LAST__, with the gap between day and night below"></svg></div>
      <div class="legend-row" id="legendMaxMin" aria-label="Chart key"></div>
      <details class="tv-cmp"><summary>The numbers behind this: 30-year means, trends and the 1984 site move</summary><div id="mmTable"></div></details>
    </div>
    <div class="card" id="rainfall">
      <h2>Annual rainfall (__NR__ / __NYRS__ years, College-equivalent mm)</h2>
      <p class="desc">Combines visually digitized MCNHS tables (1865–83), MWR (1884–85), Met Office Ten-Year Sheets via Rainfall Rescue (1886–1924), bug-corrected CEDA MIDAS, and WANHM (1967/68/78), then the Met Office HadUK-Grid 1 km cell adjusted to Marlborough College (1994–__LAST__), not a College rain gauge.</p>
      <div class="chart-frame"><svg id="svgRain" class="chart" viewBox="0 0 1120 270" role="img" aria-label="Marlborough annual rainfall, 1865 to __LAST__"></svg></div>
    </div>
    <div class="card" id="spring">
      <h2>__PRESTON_H2__</h2>
      <p class="desc">__PRESTON_PARA__</p>
      <div class="chart-frame"><svg id="svgPrestonMain" class="chart" viewBox="0 0 1120 420" role="img" aria-label="Ten-species spring flowering index against Marlborough College January to March temperature, 1865 to 1873"></svg></div>
      <div class="legend-row" id="legendPrestonMain" aria-label="Chart key"></div>
    </div>
    <div class="card" id="preston124">
      <h2>__P124_H2__</h2>
      <p class="desc">__P124_PARA__</p>
      <div class="chart-frame"><svg id="svgSens" class="chart" viewBox="0 0 1120 460" role="img" aria-label="Days earlier per degree of warming for each of Preston's 124 plants, plotted against the date each usually first flowers"></svg></div>
      <div class="legend-row" id="legendSens" aria-label="Chart key"></div>
      <p class="desc" style="margin-top:0.6rem">__P124_CAVEAT__</p>
      <div class="dl-row">
        <a class="btn-dl" href="#tab-preston" data-open="preston">Explore all 124 plants</a>
        <a class="btn-dl alt" href="data/preston_phenology_124.xlsx" download>Download the full data (.xlsx)</a>
        <a class="btn-dl alt" href="data/preston_phenology_124_observations.csv" download>Every year (.csv)</a>
      </div>
    </div>
    <div class="card companion-callout" id="phenology-companion">
      <p class="kicker">Companion site</p>
      <h2>Marlborough Phenology Explorer &amp; Spring 2027 Forecaster</h2>
      <p class="desc">This archive uses Preston’s 1865–73 flowering dates as a check on the early College temperatures. The companion site takes that flowering record further: a 44-year scan-verified series for 1865–1908 from Preston, the Marlborough College Natural History Society, and E. Meyrick’s observations in E. Mawley’s QJRMS reports; a modern 2015–2026 Wiltshire iNaturalist comparison; a 162-year Marlborough Spring Index; and a live Open-Meteo Spring 2027 flowering forecaster.</p>
      <div class="dl-row">
        <a class="btn-dl" href="https://timdaw37.github.io/marlborough-phenology/">Open the phenology explorer</a>
        <a class="btn-dl alt" href="https://github.com/TimDaw37/marlborough-phenology">Phenology repository</a>
      </div>
    </div>
    <div class="card" id="modern-audit">
      <h2>The modern data, 1994–__LAST__: HadUK-Grid, not a College thermometer</h2>
      <p class="desc">From 1994 the series is the Met Office HadUK-Grid 1 km cell containing Marlborough College, not a modern station at the College. The College station has no complete year after 1993. The modern values are quality-controlled and gridded, not homogenised; the only adjustment is a small offset from the 1961–1993 overlap, about +0.013 °C on the annual mean. Against HadCET the 1993/94 join is clean: Marlborough minus CET changes by −0.04 °C over 10 complete years either side and −0.02 °C over 15 years. The known non-climatic steps sit inside the College record: about +0.15 to +0.20 °C from 1984, and a Tmax jump of about +0.3 °C in 1990–93. Flowering dates independently confirm spring warming of the order of 1–2 °C: the JNCC UK Spring Index implies 1.3–2.5 °C against +1.36 °C observed for March–April, and Marlborough hawthorn and horse-chestnut imply 1.4–1.7 °C. Full note: <a href="modern-data-audit.html">audit of the modern data</a>.</p>
      <p class="desc"><img class="zoomable" src="charts/fig11_splice_and_phenology_audit.png" alt="1994–2025 HadUK-Grid splice and flowering-date audit: annual mean temperature across the 1993/94 splice, Tmax Tmin and daily range against HadCET, and flowering-date implied versus observed spring warming" loading="lazy" style="max-width:100%;height:auto;border:1px solid var(--border);border-radius:8px"><span class="zoom-hint">Click the chart to enlarge</span></p>
    </div>
  </section>

<div class="card" id="sources" style="max-width:1120px;margin:0 auto 1.2rem;">
  <h2>Where the record comes from</h2>
  <p class="desc">This page brings together the Marlborough weather record from several archives: the Marlborough College observations, held as Met Office MIDAS Open at CEDA; the Met Office <em>Monthly Weather Report</em>; the Met Office Ten Year Rainfall Sheets, via <em>Rainfall Rescue</em>; Met Office HadUK-Grid; neighbouring rural stations and RAF Lyneham; Central England Temperature (HadCET); and the Victorian <em>Report of the Marlborough College Natural History Society</em>, from Internet Archive scans. A short section above sets the early College temperatures against Rev. T. A. Preston’s first-flowering dates: a 10-species spring index from 1865–73 moves about seven days earlier for each extra degree, and his tables for all 124 plants, now transcribed in full, show almost every one flowering earlier in warmer years. The longer flowering series, modern Wiltshire comparison and Spring 2027 forecast are on the companion site: <a href="https://timdaw37.github.io/marlborough-phenology/">Marlborough Phenology Explorer &amp; Spring 2027 Forecaster</a>.</p>
  <p class="desc">The key source, and the one not previously brought together, is the set of 25 annual weather reports printed in the <em>Wiltshire Archaeological and Natural History Magazine</em> (WANHM) for 1954–1978, written for the Wiltshire Archaeological and Natural History Society (WANHS) by <strong>R. A. U. Jennings</strong> (1954–1965) and <strong>T. E. Rogers</strong> (1966–1978). They were read from the Internet Archive page scans. Each sets the year against the average and describes it month by month, including the freeze of early 1963 and the drought of 1976. Year-by-year summaries, with links to the scans, are below; the scans are the authority.</p>
</div>

<div class="tabs-label">Sources in detail</div>
<nav class="tabs">
  <button class="active" data-tab="wanham">WANHM 1954–1978</button>
  <button data-tab="preston">Preston 1865–1873</button>
  <button data-tab="audit">MIDAS audit &amp; rural neighbours</button>
</nav>

  <!-- WANHM reports and heatmap -->
  <section id="tab-wanham" class="panel active">
    <div class="kpi-strip inner">
      <div class="kpi"><div class="lbl">WANHM reports</div><div class="val">25</div><div class="sub">1954–1978, vols __VOLLO__–__VOLHI__ · Jennings and Rogers</div></div>
      <div class="kpi"><div class="lbl">Months tabulated</div><div class="val">300</div><div class="sub">temperature, rainfall and sunshine symbols</div></div>
      <div class="kpi"><div class="lbl">Page scans linked</div><div class="val">25</div><div class="sub">Internet Archive, exact first page of each report</div></div>
    </div>
    <div class="card" id="wanham-years">
      <h2>The 25 reports, year by year</h2>
      <p class="desc">Each summary is in our own words, with at most one short quotation. The scan link opens the Internet Archive page where the report begins. The 1954 report is signed “Reginald Jennings”; the volume index gives R. A. U. Jennings.</p>
      <div class="table-wrap"><table class="data">
        <thead><tr><th>Year</th><th>Author</th><th>WANHM volume and pages</th><th>Our summary</th><th>Page scan</th></tr></thead>
        <tbody>__WAN_TABLE__</tbody>
      </table></div>
      <p class="desc" style="margin-top:0.8rem">All summaries on one page: <a href="wanhm-summaries.html">WANHM year-by-year summaries</a>. The monthly symbols are in <a href="__GH__data/wanham_monthly_anomalies_1954_1978.csv" target="_blank" rel="noopener">wanham_monthly_anomalies_1954_1978.csv</a> and shown as the heatmap below.</p>
    </div>
    <div class="card">
      <h2>The monthly record: WANHM heatmap (1954–1978, 300 months)</h2>
      <p class="desc">Standardized from R. A. U. Jennings (1954–1965, with 1954–55 rainfall sign-reversal corrected and 1959/1962–65 column swaps aligned) and T. E. Rogers (1966–1978). Click any cell to read the contemporary monthly gloss and county highlights.</p>
      <div class="controls">
        <button class="pill active" data-var="t">Temperature (T)</button>
        <button class="pill" data-var="r">Rainfall (R)</button>
        <button class="pill" data-var="s">Sunshine (S)</button>
        <span style="margin-left:auto;color:var(--muted);font-size:0.8rem">Scale: <strong>---</strong> (−3 extreme low) · <strong>O</strong> (average) · <strong>+++</strong> (+3 extreme high)</span>
      </div>
      <p class="scroll-cue">Swipe sideways to see every month</p>
      <div class="hm-grid" id="hmWrap"></div>
      <div class="detail-box" id="wanDetail">
        <h3>Click any month cell above to inspect archival details</h3>
        <p style="margin:0;color:var(--muted)">Try <strong>Jan 1963</strong> (Big Freeze, −3), <strong>Oct 1960</strong> (historic deluge, +3), <strong>Jul 1976</strong> (Great Drought &amp; dry River Kennet, +3 Temp / −3 Rain), or <strong>Oct 1969</strong> (driest October since 1865).</p>
      </div>
    </div>
  </section>

  <!-- TAB 3: PRESTON PHENOLOGY -->
  <section id="tab-preston" class="panel">
    <div class="card">
      <h2>Rev. T. A. Preston’s flowering tables, Marlborough, 1865–1873: all 124 plants</h2>
      <p class="desc">Transcribed from Preston’s tables in <em>MCNHS Report No. 18</em> (Christmas 1873, pp. 96–166; one table per species on pp. 105–166). For each plant he gave the first-flowering date in each of the nine years, the mean temperature, daily rainfall and rainy days of the six weeks before, nine-year averages, and the length of flowering for 1869–73. Search or sort the table, then choose a plant to see its nine years. Latin names are as he printed them; the modern name follows. The <em>Days earlier per °C</em> column is our fit against the College temperature over the 60 days before the plant’s usual date.</p>
      <div class="controls p124-controls">
        <label>Search: <input type="search" id="p124q" placeholder="name, e.g. hawthorn or Orchis" autocomplete="off"></label>
        <label>Show: <select id="p124f"><option value="all">All 124</option><option value="sig">Clear link (p &lt; 0.05)</option><option value="early">Flowering Jan–Mar</option><option value="apr">April</option><option value="may">May</option><option value="jun">June</option><option value="flag">With flagged values</option></select></label>
        <span id="p124count" style="color:var(--muted);font-size:0.83rem"></span>
      </div>
      <div class="p124-wrap"><table class="data p124" id="tblP124"></table></div>
    </div>
    <div class="card" id="p124detail">
      <div class="controls">
        <label>Plant:
          <select id="spSelect"></select>
        </label>
        <span id="spMeta" style="color:var(--muted);font-size:0.83rem"></span>
      </div>
      <div style="display:grid;grid-template-columns:1.25fr 1fr;gap:1.2rem;align-items:start" id="prestonGrid">
        <svg id="svgPreston" class="chart" viewBox="0 0 640 370" role="img" aria-label="First-flowering date against temperature for the chosen plant, 1865 to 1873"></svg>
        <div style="overflow-x:auto">
          <table class="data" id="tblPreston"></table>
        </div>
      </div>
      <p class="desc" id="spNote" style="margin-top:0.6rem"></p>
    </div>
    <div class="card">
      <h2>Download the data</h2>
      <p class="desc">Every value is as printed in 1873, with its page and a link to the scan. Please cite: Rev. T. A. Preston, <em>Report of the Marlborough College Natural History Society</em> No. 18 (Christmas 1873), pp. 96–166 (<a href="https://archive.org/details/reportmarlborou01unkngoog">Internet Archive scan</a>); transcribed by Tim Daw, Sarsen.org (2026). Column meanings are in the <a href="data-dictionary.html">data dictionary</a> and on the workbook’s dictionary sheet.</p>
      <div class="dl-row">
        <a class="btn-dl" href="data/preston_phenology_124.xlsx" download>Workbook, all sheets (.xlsx)</a>
        <a class="btn-dl alt" href="data/preston_phenology_124_observations.csv" download>Every species-year (.csv, 1,116 rows)</a>
        <a class="btn-dl alt" href="data/preston_phenology_124_species.csv" download>One row per species (.csv)</a>
        <a class="btn-dl alt" href="data/preston_phenology_124_flags.csv" download>Flags and notes (.csv)</a>
      </div>
    </div>
  </section>

  <!-- TAB 4: MIDAS AUDIT & OPEN DATA -->
  <section id="tab-audit" class="panel">
    <div class="card">
      <h2>Forensic Audit of Met Office CEDA MIDAS Open (<code>00891_marlborough</code>, dv-202607)</h2>
      <p class="desc">Comparing all 514 overlapping months (1889–1960) of MIDAS <code>uk-daily-rain-obs</code> (using standard Met Office <code>ob_date − 1 day</code> rainfall-day attribution, MAE = 0.51 mm) against the official Met Office National Meteorological Archive Ten-Year Sheets (Station 1530, <code>SU185686</code>) revealed <strong>three unflagged archival ingestion defects</strong>, all carrying passing QC flags (<code>prcp_amt_q ∈ {0, 10000}</code>):</p>
      <div class="table-wrap"><table class="data">
        <thead>
          <tr><th>Defect / Period</th><th>Affected MIDAS File</th><th class="num">MIDAS Stored</th><th class="num">Official Ten-Year Sheet</th><th class="num">Ratio</th><th>Root Cause &amp; Status</th></tr>
        </thead>
        <tbody>
          <tr><td><strong>A. Full Year 1960</strong><br><span style="color:var(--muted);font-size:0.77rem">10/12 months exact to 4 sig. figs</span></td><td><code>..._00891_marlborough_qcv-1_1960.csv</code></td><td class="num"><strong>438.8 mm</strong></td><td class="num">43.71 in (<strong>1,110.2 mm</strong>)</td><td class="num"><code>0.3952</code></td><td><span class="badge b-red">Omitted ×2.54 (10×in as mm)</span></td></tr>
          <tr><td><strong>B. August 1932</strong><br><span style="color:var(--muted);font-size:0.77rem">All 31 days QC=0</span></td><td><code>..._00891_marlborough_qcv-1_1932.csv</code></td><td class="num"><strong>26.2 mm</strong></td><td class="num">2.62 in (<strong>66.5 mm</strong>)</td><td class="num"><code>0.3937</code></td><td><span class="badge b-red">Omitted ×2.54 (exact 1/2.54)</span></td></tr>
          <tr><td><strong>C. June 1951</strong><br><span style="color:var(--muted);font-size:0.77rem">All 30 days = 0.0, QC=0</span></td><td><code>..._00891_marlborough_qcv-1_1951.csv</code></td><td class="num"><strong>0.0 mm</strong></td><td class="num">0.95 in (<strong>24.1 mm</strong>)</td><td class="num"><code>0.0000</code></td><td><span class="badge b-red">Unflagged 30-day zero-fill</span></td></tr>
          <tr><td><strong>All other 500+ months (1889–1959)</strong></td><td>All other <code>qcv-1</code> files</td><td class="num">Matches TYS</td><td class="num">MAE = 0.51 mm</td><td class="num"><code>1.000</code></td><td><span class="badge b-green">Verified exact match</span></td></tr>
        </tbody>
      </table></div>
      <p class="desc" style="margin-top:0.8rem"><strong>Corroboration from neighbouring MIDAS stations:</strong> Porton (<code>00892</code>, 32 km S) records <strong>1,107.4 mm</strong> and Larkhill (<code>00888</code>, 24 km S) records <strong>1,058.1 mm</strong> in 1960 (and <code>14.9 mm</code> in Jun 1951), confirming all three rainfall defects are isolated to <code>00891_marlborough</code>.</p>
    </div>
    <div class="card">
      <h2>Six-Station Rural MIDAS Audit (1921–1996): Zero Urban Heat Island Drift</h2>
      <p class="desc">Marlborough College compared against a composition-bias-free fixed-effects composite of six non-airfield rural MIDAS stations within 40 km: <strong>Larkhill</strong> (24 km, 132 m), <strong>Porton</strong> (32 km, 111 m), <strong>Lambourn</strong> (21 km, 192 m), <strong>Letcombe Regis</strong> (26 km, 107 m), <strong>Lacock</strong> (26 km, 49 m), and <strong>Leckford</strong> (38 km, 117 m).</p>
      <div class="table-wrap"><table class="data">
        <thead>
          <tr><th>Audit Test (Marlborough − Reference)</th><th>Span (n)</th><th class="num">ΔTmin Drift</th><th class="num">ΔTmean Drift</th><th>Key Finding</th></tr>
        </thead>
        <tbody>
          <tr><td><strong>vs. 6-Station Rural Composite</strong></td><td>1921–1993 (67 yr)</td><td class="num"><strong>+0.002 °C/dec</strong> (p=0.88)</td><td class="num">−0.024 °C/dec</td><td><span class="badge b-green">Zero UHI</span> · Valley cold pool (−0.54°C Tmin)</td></tr>
          <tr><td><strong>vs. Open Salisbury Plain (Larkhill)</strong></td><td>1921–1979 (53 yr)</td><td class="num"><strong>+0.012 °C/dec</strong> (p=0.52)</td><td class="num">−0.040 °C/dec</td><td>Flat in all 4 seasons; −1.17°C SON nights</td></tr>
          <tr><td><strong>1990–1993 College Tmax Step</strong></td><td>1959–1993 (31 yr)</td><td class="num">−0.53 °C mean</td><td class="num">+0.37 °C Tmax jump</td><td><span class="badge b-red">SNHT T=14.9 at 1990</span> (Lyneham remained flat)</td></tr>
          <tr><td><strong>RAF Lyneham vs. Rural Composite</strong></td><td>1966–1988 (23 yr)</td><td class="num">—</td><td class="num">Zero 1984 step</td><td><span class="badge b-green">Vindicates pre-1984 datum</span> (+0.301°C/dec)</td></tr>
        </tbody>
      </table></div>
    </div>
    <div class="card">
      <h2>Download Verified Open Datasets (CSV)</h2>
      <p class="desc">All datasets below are visually verified from primary archival scans and embedded directly in this interactive page for one-click download and reuse.</p>
      <div class="dl-row">
        <button class="btn-dl" onclick="downloadCSV('master')">⬇ Master series (1865–__LAST__)</button>
        <button class="btn-dl" onclick="downloadCSV('wanham')">⬇ WANHM Monthly Anomalies (1954–1978, 300 rows)</button>
        <button class="btn-dl" onclick="downloadCSV('preston')">⬇ Preston spring index (1865–1873, 14 species)</button>
        <a class="btn-dl" href="data/preston_phenology_124.xlsx" download>⬇ Preston, all 124 species (.xlsx)</a>
      </div>
    </div>
  </section>
</main>

<section class="contents" id="contents">
  <h2>Everything in this repository (__NFILES__ files, __NMB__ MB)</h2>
  <p class="desc">Every public file is linked below, grouped by what it is. Reading pages (summaries, methods, the data dictionary and so on) open on this site. Data, charts and scripts open on GitHub in a new tab. Not included: the verbatim WANHM report text (copyright; use the scans), the raw MIDAS daily files (fetch them with the downloaders in <code>scripts/</code>), and other people’s station data.</p>
  <div class="dl-row">
    <a class="btn-dl" href="data/marlborough_master_1865_2025_annual.csv" download>Download the master series (.csv)</a>
    <a class="btn-dl alt" href="__GH__data/marlborough_master_1865_2025_annual.csv" target="_blank" rel="noopener">View the master series on GitHub</a>
    <button class="btn-dl alt" type="button" id="copyCite">Copy citation</button>
  </div>
  __CONTENTS_HTML__
</section>

<div class="tooltip" id="tip"></div>
<div class="lightbox" id="lightbox" hidden><img alt=""></div>
<a class="to-top" href="#top" id="toTop">Back to top</a>

<footer>
  <div class="wrap">Compiled from <em>The Wiltshire Archaeological and Natural History Magazine</em> (1954–1978), <em>Marlborough College Natural History Society Reports</em> (1865–1883), Met Office <em>Monthly Weather Reports</em> (1884–1885, 1905–1920), Met Office Ten-Year Sheets / <em>Rainfall Rescue</em>, and Met Office CEDA MIDAS Open (<code>00891_marlborough</code>). Year-by-year summaries of the WANHM weather reports, with links to the page scans (see also the <a href="#contents">list of every file</a>): <a href="wanhm-summaries.html">WANHM year-by-year summaries</a>. Also on this site: <a href="methods.html">methods</a>, <a href="data-dictionary.html">data dictionary</a>, <a href="modern-data-audit.html">modern data audit</a> and <a href="changelog.html">changelog</a>. Companion archive: <a href="https://timdaw37.github.io/marlborough-phenology/">Marlborough Phenology Explorer &amp; Spring 2027 Forecaster</a>. The 1984–1996 overlap between Marlborough College (MIDAS 00891) and Eric Gilbert's Windrush Weather station agrees closely (monthly temperature r ≈ 0.997, rainfall r ≈ 0.975) and was used only as an independent check. Thanks to Eric Gilbert, https://www.windrushweather.co.uk/. Compiled by Tim Daw, Sarsen.org.
  </div>
</footer>

<script>
const DATA = __PAYLOAD_JSON__;
const tip = document.getElementById('tip');
function showTip(e, html) {
  tip.innerHTML = html;
  tip.style.opacity = 1;
  const x = Math.min(window.innerWidth - 330, e.clientX + 14);
  const y = Math.min(window.innerHeight - 140, e.clientY + 14);
  tip.style.left = Math.max(8, x) + 'px';
  tip.style.top = Math.max(8, y) + 'px';
}
function hideTip() { tip.style.opacity = 0; }

// Tabs
function showPanel(name) {
  document.querySelectorAll('nav.tabs button').forEach(b => b.classList.toggle('active', b.dataset.tab === name));
  document.querySelectorAll('section.panel').forEach(p => p.classList.toggle('active', p.id === 'tab-' + name));
}
document.querySelectorAll('nav.tabs button').forEach(btn => {
  btn.addEventListener('click', () => showPanel(btn.dataset.tab));
});
document.querySelectorAll('a[href="#wanham-years"]').forEach(a => {
  a.addEventListener('click', () => showPanel('wanham'));
});
document.querySelectorAll('a[href="#tab-preston"]').forEach(a => {
  a.addEventListener('click', () => showPanel('preston'));
});

// OLS Helper
function ols(pts) {
  const n = pts.length;
  if (n < 3) return null;
  let sx=0, sy=0, sxx=0, syy=0, sxy=0;
  for (const [x,y] of pts) { sx+=x; sy+=y; }
  const mx = sx/n, my = sy/n;
  for (const [x,y] of pts) { sxx+=(x-mx)**2; syy+=(y-my)**2; sxy+=(x-mx)*(y-my); }
  const m = sxy/sxx, b = my - m*mx;
  const r = sxy / Math.sqrt(Math.max(1e-12, sxx*syy));
  return { n, m, b, r, meanY: my };
}

function srcColor(src) {
  if (!src) return '#999';
  if (src.includes('HadUK')) return '#d1495b';
  if (src.includes('NHS')) return '#1b4965';
  if (src.includes('MWR') || src.includes('Rainfall Rescue') || src.includes('Ten-Year Sheet')) return '#7b2cbf';
  return '#0a9396';
}

// =========================================================================
// TAB 1: CLIMATE EXPLORER
// =========================================================================

// =========================================================================
// TREND VIEWS (a\u2013e)
// =========================================================================
const TV = DATA.tv, TS = TV.series, TM = TV.marlborough, TC = TV.cet, OFF = TV.cet_offset_c;
const sg2 = v => (v >= 0 ? '+' : '\u2212') + Math.abs(v).toFixed(2);
function tvPoly(arr, y1, y2, xS, yS, off) {
  const p = [];
  for (let i = 0; i < TS.year.length; i++) {
    const yr = TS.year[i];
    if (yr < y1 || yr > y2 || arr[i] === null) continue;
    p.push(xS(yr).toFixed(1) + ',' + yS(arr[i] + off).toFixed(1));
  }
  return p.join(' ');
}
function tvStep(arr, y1, y2, xS, yS, off) {
  let d = '', prev = null;
  for (let i = 0; i < TS.year.length; i++) {
    const yr = TS.year[i];
    if (yr < y1 || yr > y2 || arr[i] === null) continue;
    const v = arr[i] + off;
    if (prev === null) d += `M${xS(yr).toFixed(1)},${yS(v).toFixed(1)}`;
    else if (Math.abs(v - prev) > 1e-9) d += `L${xS(yr - 0.5).toFixed(1)},${yS(prev).toFixed(1)}L${xS(yr - 0.5).toFixed(1)},${yS(v).toFixed(1)}`;
    d += `L${xS(yr).toFixed(1)},${yS(v).toFixed(1)}`;
    prev = v;
  }
  return d;
}
// LOESS and the centred running mean get their own colours, so neither is mistaken for HadUK-Grid (red) or the trailing normal (navy).
const COL_LOESS = '#e08e0b', COL_RUN30 = '#111827', COL_FIT = '#9b2226', COL_CMP = '#6f7a86';
function renderLegend(view, showHC, showWmo, cmp) {
  const dot = (c, t) => `<span class="legend-item"><span class="swatch" style="background:${c};border-radius:50%"></span>${t}</span>`;
  const ln = (c, t, dash, w) => `<span class="legend-item"><span class="lsw" style="border-top:${w || 3}px ${dash || 'solid'} ${c}"></span>${t}</span>`;
  let h = dot('#1b4965', '1865\u201383 Victorian College records (MCNHS)')
    + dot('#7b2cbf', '1884\u201385 &amp; 1905\u201320 Met Office Monthly Weather Report')
    + dot('#0a9396', '1889\u201393 &amp; 1921\u201393 College record (MIDAS at CEDA)')
    + dot('#d1495b', '1994\u2013__LAST__ Met Office HadUK-Grid 1 km cell, adjusted to Marlborough College');
  if (showHC) h += ln('#b0b8c1', 'HadCET (central England), shifted to match Marlborough', 'solid', 3);
  if (showWmo) h += ln('#16384f', 'Trailing 30-year normal (WMO)', 'solid', 4);
  if (view === 'smooth') h += ln(COL_LOESS, 'Smooth curve (LOESS)', 'solid', 3) + ln(COL_RUN30, 'Centred 30-year running mean', 'dotted', 3);
  else if (view === 'linear') h += ln(COL_FIT, 'Straight-line trend', 'dashed', 3);
  else if (view === 'steps') h += ln(COL_FIT, 'Step-change fit (flat segments)', 'solid', 3);
  else if (view === 'hinge') h += ln(COL_FIT, 'Hinge fit (two lines, one bend)', 'solid', 3);
  else if (view === 'co2') h += ln(COL_FIT, 'Straight-line fit to ln CO\u2082', 'solid', 3) + ln('#6c757d', 'Atmospheric CO\u2082 (right-hand axis)', 'dashed', 2);
  if (cmp && view !== 'none') h += ln(COL_CMP, 'The same fit for HadCET', view === 'linear' ? 'dotted' : 'dashed', 3);
  document.getElementById('legendTemp').innerHTML = h;
}

function drawTrendView(view, y1, y2, xS, yS, sub, tFit) {
  const cmp = document.getElementById('chkTvCet').checked;
  const RED = '#9b2226', GREY = '#6f7a86', F = TS.fits_marlborough, G = TS.fits_cet;
  let h = '';
  const band = (a, b, col) => { const x0 = xS(Math.max(y1, a)), x1 = xS(Math.min(y2, b)); return x1 > x0 ? `<rect x="${x0.toFixed(1)}" y="18" width="${(x1-x0).toFixed(1)}" height="276" fill="${col}" opacity="0.10"/>` : ''; };
  if (view === 'linear') {
    if (tFit) h += `<line x1="${xS(y1)}" y1="${yS(tFit.b + tFit.m*y1)}" x2="${xS(y2)}" y2="${yS(tFit.b + tFit.m*y2)}" stroke="${RED}" stroke-width="2.2" stroke-dasharray="6,4"/>`;
    if (cmp) {
      const f = ols(sub.filter(d => d.tp !== null && d.hc !== null).map(d => [d.y, d.hc]));
      if (f) h += `<line x1="${xS(y1)}" y1="${yS(f.b + f.m*y1 + OFF)}" x2="${xS(y2)}" y2="${yS(f.b + f.m*y2 + OFF)}" stroke="${GREY}" stroke-width="2" stroke-dasharray="2,4"/>`;
    }
  } else if (view === 'smooth') {
    h += `<polyline fill="none" stroke="${COL_LOESS}" stroke-width="2.8" points="${tvPoly(F.loess, y1, y2, xS, yS, 0)}"/>`;
    h += `<polyline fill="none" stroke="${COL_RUN30}" stroke-width="2.4" stroke-dasharray="1.5,3.5" stroke-linecap="round" points="${tvPoly(F.running30, y1, y2, xS, yS, 0)}"/>`;
    if (cmp) h += `<polyline fill="none" stroke="${GREY}" stroke-width="2" stroke-dasharray="6,4" points="${tvPoly(G.loess, y1, y2, xS, yS, OFF)}"/>`;
  } else if (view === 'steps') {
    for (const b of TM.steps.breakpoints) if (b.range90) h += band(b.range90[0] - 0.5, b.range90[1] - 0.5, RED);
    h += `<path fill="none" stroke="${RED}" stroke-width="2.8" d="${tvStep(F.steps, y1, y2, xS, yS, 0)}"/>`;
    for (const b of TM.steps.breakpoints) { const bx = b.first_year_of_new_segment - 0.5; if (bx >= y1 && bx <= y2) h += `<line x1="${xS(bx)}" x2="${xS(bx)}" y1="18" y2="294" stroke="${RED}" stroke-dasharray="1,4" opacity="0.7"/>`; }
    if (cmp) h += `<path fill="none" stroke="${GREY}" stroke-width="2" stroke-dasharray="6,4" d="${tvStep(G.steps, y1, y2, xS, yS, OFF)}"/>`;
  } else if (view === 'hinge') {
    h += band(TM.hinge.year_range90[0], TM.hinge.year_range90[1], RED);
    h += `<polyline fill="none" stroke="${RED}" stroke-width="2.8" points="${tvPoly(F.hinge, y1, y2, xS, yS, 0)}"/>`;
    if (TM.hinge.year >= y1 && TM.hinge.year <= y2) h += `<line x1="${xS(TM.hinge.year)}" x2="${xS(TM.hinge.year)}" y1="18" y2="294" stroke="${RED}" stroke-dasharray="1,4" opacity="0.7"/>`;
    if (cmp) h += `<polyline fill="none" stroke="${GREY}" stroke-width="2" stroke-dasharray="6,4" points="${tvPoly(G.hinge, y1, y2, xS, yS, OFF)}"/>`;
  } else if (view === 'co2') {
    h += `<polyline fill="none" stroke="${RED}" stroke-width="2.6" points="${tvPoly(F.co2fit, y1, y2, xS, yS, 0)}"/>`;
    if (cmp) h += `<polyline fill="none" stroke="${GREY}" stroke-width="2" stroke-dasharray="6,4" points="${tvPoly(G.co2fit, y1, y2, xS, yS, OFF)}"/>`;
  }
  return h;
}
function renderTvNotes(view) {
  const note = document.getElementById('tvNote'), wrap = document.getElementById('tvWrap');
  const sc = document.getElementById('svgCo2Sc'), cmpEl = document.getElementById('tvCmp');
  const all = 'Fits shown on the chart use all years 1865\u20132025, whatever span is selected. Step changes and a smooth CO\u2082-driven rise can fit the same data about equally well (see the table below), so the shape of a fit does not prove what caused the change. HadCET is plotted shifted by ' + sg2(OFF) + ' \u00b0C, the mean Marlborough-minus-CET difference at the same years.';
  const L = TM.linear, Lc = TC.linear, S = TM.smooth, H = TM.hinge, Hc = TC.hinge, C = TM.co2, Cc = TC.co2, ST = TM.steps, SC = TC.steps;
  let t = '';
  if (view === 'linear') {
    t = `<p><strong>a. Single straight line.</strong> One line through every annual mean: <strong>${sg2(L.per_decade)} \u00b0C per decade</strong> (95% range ${sg2(L.ci95[0])} to ${sg2(L.ci95[1])}, widened for year-to-year persistence), about ${(L.per_decade*16).toFixed(1)} \u00b0C over the 160 years; R\u00b2 ${L.r2}. HadCET at the same years, same method: ${sg2(Lc.per_decade)} \u00b0C per decade. The line drawn follows the span selected above.</p>
         <p class="lim"><strong>Limits.</strong> It assumes steady change. The points sit below the line early, and above it after about 1990, so the line understates recent warming and overstates early warming. Use it as a single headline number, not a description of the shape.</p>`;
  } else if (view === 'smooth') {
    t = `<p><strong>b. Smooth curve.</strong> The orange curve is a LOESS fit (each point a straight-line fit to the nearest 30% of years); the dotted black line is a centred 30-year running mean. LOESS runs from ${S.loess_first.toFixed(2)} \u00b0C in 1865 to ${S.loess_last.toFixed(2)} \u00b0C in 2025, rising ${sg2(S.last30_per_decade)} \u00b0C per decade over the last 30 years. It follows a slow rise to the 1970s and a steeper one after. R\u00b2 ${S.r2} (about ${S.edf} effective parameters).</p>
         <p class="lim"><strong>Limits.</strong> The window length sets how bumpy the curve is. The ends are less reliable because there are fewer neighbouring years, and there is no uncertainty band. The 1886\u20131904 temperature gap is bridged, not measured.</p>`;
  } else if (view === 'steps') {
    const bp = ST.breakpoints.map(b => `<strong>${b.first_year_of_new_segment}</strong> (90% range ${b.range90[0]}\u2013${b.range90[1]}; jump ${sg2(b.jump)} \u00b0C)`).join('; ');
    const seg = ST.segments.map(s => `${s.start}\u2013${s.end}: <strong>${s.mean.toFixed(2)} \u00b0C</strong> (\u00b1${s.se.toFixed(2)})`).join(' \u00b7 ');
    const byk = Object.entries(ST.by_k).map(([k, v]) => `${k} break${k === '1' ? '' : 's'}: ${v.breakpoints.join(', ') || 'none'} (BIC ${v.bic})`).join('; ');
    t = `<p><strong>c. Step changes (\u201cpunctuated\u201d view).</strong> Flat segments with sudden jumps, at breakpoints found by a least-squares search of every possible set of breaks (each segment at least ${ST.min_segment} observed years; the number of breaks chosen by BIC). It picks ${ST.k}: ${bp}. Segment means (\u00b1 standard error): ${seg}. R\u00b2 ${ST.r2}. Shaded bands are 90% bootstrap ranges for each breakpoint year.</p>
         <p>HadCET at the same years picks ${SC.breakpoints.map(b => b.first_year_of_new_segment).join(' and ')}; with a minimum of 20 years, Marlborough picks ${ST.min20.breakpoints.join(' and ') || 'none'}.</p>
         <p class="lim"><strong>Limits.</strong> The choice of the number of breaks is not clear-cut: ${byk}. A difference of a few BIC units is not decisive, and year-to-year persistence makes extra breaks look better than they are. The 1920 break is poorly located. The raw College series also has a station step near 1990 that the MIDAS audit tab flags (RAF Lyneham did not show it), and HadCET\u2019s matching jump comes a few years later (1994\u20131997), so the 1990 date is not purely climate. Years from 1994 are the HadUK-Grid 1 km cell adjusted to the College, not a College thermometer.</p>`;
  } else if (view === 'hinge') {
    t = `<p><strong>d. Hinge (piecewise-linear).</strong> Two straight lines joined at one year, the year chosen by least squares (each side at least ${ST.min_segment} years): <strong>${H.year}</strong> (90% bootstrap range ${H.year_range90[0]}\u2013${H.year_range90[1]}). Before it the slope is ${sg2(H.slope_before_per_decade)} \u00b0C per decade (range ${sg2(H.slope_before_range90[0])} to ${sg2(H.slope_before_range90[1])}); after it ${sg2(H.slope_after_per_decade)} (range ${sg2(H.slope_after_range90[0])} to ${sg2(H.slope_after_range90[1])}). R\u00b2 ${H.r2}. HadCET: hinge at ${Hc.year}, ${sg2(Hc.slope_before_per_decade)} then ${sg2(Hc.slope_after_per_decade)}.</p>
         <p class="lim"><strong>Limits.</strong> It assumes exactly one bend, and the bend is a modelling choice: a smooth acceleration would also fit. The bend year is only known to within about \u00b115 years. The College station step near 1990 is part of this record too.</p>`;
  } else if (view === 'co2') {
    t = `<p><strong>e. CO\u2082 overlay.</strong> The dashed grey line is atmospheric CO\u2082 (right-hand axis: Law Dome ice core to 1958, NOAA Mauna Loa from 1959). The red line is the best straight-line fit of annual temperature to ln(CO\u2082). <strong>R\u00b2 = ${C.r2}</strong> (r = ${C.r}) for Marlborough over ${TV.years_used} years; HadCET at the same years gives R\u00b2 ${Cc.r2}. Since 1961 alone: ${C.r2_1961_2025}. The fit implies ${sg2(C.per_doubling)} \u00b0C per doubling of CO\u2082 (95% range ${sg2(C.per_doubling_ci95[0])} to ${sg2(C.per_doubling_ci95[1])}).</p>
         <p class="lim"><strong>Limits.</strong> Temperature and CO\u2082 both rise with time, so any rising trend would correlate with CO\u2082; a high R\u00b2 shows they move together, not why. The \u201cper doubling\u201d figure lumps in everything else that changed (other gases, aerosols, land use, station changes) and is a single site, not the global sensitivity. The ice-core part of the CO\u2082 series is smoothed to about decade resolution.</p>`;
  } else {
    t = '<p>No trend view selected.</p>';
  }
  note.innerHTML = t + (view !== 'none' ? `<p style="margin-top:0.6rem;font-size:0.82rem;color:var(--muted)">${all}</p>` : '');
  // CO2 scatter
  if (view === 'co2') {
    wrap.classList.add('with-sc'); sc.style.display = 'block';
    const W = 360, Hh = 270, pl = 44, pr = 10, pt = 22, pb = 40;
    const xs = x => pl + (x - 0) / 0.45 * (W - pl - pr), ys = v => pt + (1 - (v - 7.2) / (11.2 - 7.2)) * (Hh - pt - pb);
    let g = `<text x="${pl}" y="14" font-size="11" font-weight="700" fill="#1b4965">Temperature against ln(CO\u2082 / 280 ppm)</text>`;
    for (let v = 8; v <= 11; v++) g += `<line x1="${pl}" x2="${W-pr}" y1="${ys(v)}" y2="${ys(v)}" stroke="#e6e2da" stroke-dasharray="3,3"/><text x="${pl-6}" y="${ys(v)+4}" text-anchor="end" font-size="10" fill="#5a6577">${v}\u00b0C</text>`;
    for (let x = 0; x <= 0.4; x += 0.1) g += `<text x="${xs(x)}" y="${Hh-22}" text-anchor="middle" font-size="10" fill="#5a6577">${x.toFixed(1)}</text>`;
    g += `<text x="${(pl+W-pr)/2}" y="${Hh-6}" text-anchor="middle" font-size="10" fill="#5a6577">ln(CO\u2082 / 280)  (0.1 \u2248 +10% CO\u2082; colour: blue 1865 \u2192 red 2025)</text>`;
    for (let i = 0; i < TS.year.length; i++) {
      if (TS.marlborough[i] === null) continue;
      const lx = Math.log(TS.co2_ppm[i] / 280), hue = 220 - 220 * (TS.year[i] - 1865) / 160;
      g += `<circle cx="${xs(lx).toFixed(1)}" cy="${ys(TS.marlborough[i]).toFixed(1)}" r="3" fill="hsl(${hue},70%,46%)" opacity="0.85"/>`;
    }
    const lo = 0.02, hi = 0.43, fy = x => C.intercept_at_mean + C.slope_per_unit_ln * (x - C.mean_ln);
    g += `<line x1="${xs(lo)}" y1="${ys(fy(lo))}" x2="${xs(hi)}" y2="${ys(fy(hi))}" stroke="#9b2226" stroke-width="2.2"/>`;
    g += `<text x="${pl+8}" y="${pt+16}" font-size="13" font-weight="800" fill="#9b2226">R\u00b2 = ${C.r2}</text><text x="${pl+8}" y="${pt+31}" font-size="10.5" fill="#5a6577">HadCET, same years: ${Cc.r2}</text>`;
    sc.innerHTML = g;
  } else { wrap.classList.remove('with-sc'); sc.style.display = 'none'; sc.innerHTML = ''; }
  // comparison table
  const rows = TM.comparison.map((m, i) => `<tr><td>${m.model.replace('CO2', 'CO\u2082')}</td><td class="num">${m.r2.toFixed(3)}</td><td class="num">${TC.comparison[i].r2.toFixed(3)}</td><td class="num">${m.rmse.toFixed(2)}</td><td class="num">${m.params}</td><td class="num">${m.bic}</td></tr>`).join('');
  cmpEl.innerHTML = `<div class="table-wrap"><table class="data"><thead><tr><th>View</th><th class="num">R\u00b2 Marlborough</th><th class="num">R\u00b2 HadCET</th><th class="num">Typical error (\u00b0C)</th><th class="num">Free parameters</th><th class="num">BIC (lower = better)</th></tr></thead><tbody>${rows}</tbody></table></div>
    <p style="color:var(--muted);margin:0.5rem 0 0">More flexible views fit better by construction; BIC charges for the extra parameters. The straight line is clearly worse than the others, but the others are close to each other, and with year-to-year persistence differences of a few BIC units are not decisive. ${TV.years_used} years used (years without a Marlborough value are skipped). Method: <a href="methods.html">METHODS.md</a>; results: <a href="__GH__data/marlborough_trend_views.json" target="_blank" rel="noopener">marlborough_trend_views.json</a>; figure: <a href="__GH__charts/fig9_marlborough_trend_views.png" target="_blank" rel="noopener">fig9</a>.</p>`;
}

// ---- Days and nights: mean daily maximum and minimum (data/marlborough_maxmin_annual_1865_2025.csv) ----
const MM_HOT = '#c2410c', MM_COLD = '#1d4ed8', MM_GAP = '#0f172a', MM_GREY = '#8795a8';
function mmLoess(xs, ys, span) {
  const n = xs.length, k = Math.max(3, Math.ceil(span * n)), out = [];
  for (const x0 of xs) {
    const d = xs.map(x => Math.abs(x - x0)), h = [...d].sort((a, b) => a - b)[k - 1] || 1;
    let sw = 0, swx = 0, swy = 0, swxx = 0, swxy = 0;
    for (let i = 0; i < n; i++) {
      const u = d[i] / h, w = u < 1 ? Math.pow(1 - u * u * u, 3) : 0, x = xs[i] - x0;
      sw += w; swx += w * x; swy += w * ys[i]; swxx += w * x * x; swxy += w * x * ys[i];
    }
    const den = sw * swxx - swx * swx;
    out.push(Math.abs(den) < 1e-12 ? swy / sw : (swxx * swy - swx * swxy) / den);
  }
  return out;
}
function renderMaxMin() {
  const M = DATA.mm, svg = document.getElementById('svgMaxMin');
  const useCet = document.getElementById('chkMmCet').checked, usePre = document.getElementById('chkMmPre').checked;
  const avail = svg.parentElement.clientWidth || 1000, narrow = avail < 700;
  // Narrow screens get their own layout (fewer, larger labels, taller panels) so the text stays readable without sideways scrolling.
  const W = narrow ? 360 : 1120, H = narrow ? 600 : 480, pl = narrow ? 42 : 62, pr = narrow ? 10 : 18;
  const p1t = narrow ? 26 : 22, p1b = narrow ? 372 : 300, p2t = narrow ? 432 : 346, p2b = narrow ? 548 : 432;
  const fs = narrow ? 11 : 12, r = narrow ? 2 : 2.6, xStep = narrow ? 40 : 20, xFirst = narrow ? 1880 : 1880;
  const y0 = 1865, y1 = M.y[M.y.length - 1];
  const xS = y => pl + (y - y0) / (y1 - y0) * (W - pl - pr);
  const idx = M.y.map((y, i) => i);
  const col = (k) => idx.filter(i => M[k][i] !== null).map(i => [M.y[i], M[k][i]]);
  const tx = col(usePre ? 'px' : 'tx'), tn = col(usePre ? 'pn' : 'tn'), hx = col('hx'), hn = col('hn'), cx = col('cx'), cn = col('cn');
  const gap = hx.map(([y, v], i) => [y, v - hn[i][1]]);
  const cgap = cx.filter(([y]) => cn.some(p => p[0] === y)).map(([y, v]) => [y, v - cn.find(p => p[0] === y)[1]]);
  const sm = pts => { const l = mmLoess(pts.map(p => p[0]), pts.map(p => p[1]), 0.3); return pts.map((p, i) => [p[0], l[i]]); };
  const all1 = [...tx, ...tn, ...hx, ...hn, ...(useCet ? [...cx, ...cn] : [])].map(p => p[1]);
  const lo = Math.floor(Math.min(...all1) / 2) * 2 - 0, hi = Math.ceil(Math.max(...all1) / 2) * 2;
  const yA = v => p1b - (v - lo) / (hi - lo) * (p1b - p1t);
  const all2 = [...gap, ...(useCet ? cgap : [])].map(p => p[1]);
  const g0 = Math.floor((Math.min(...all2) - 0.05) * 2) / 2, g1 = Math.ceil((Math.max(...all2) + 0.05) * 2) / 2;
  const yB = v => p2b - (v - g0) / (g1 - g0) * (p2b - p2t);
  const poly = (pts, yf) => pts.map(([y, v]) => `${xS(y).toFixed(1)},${yf(v).toFixed(1)}`).join(' ');
  const smH = sm(hx), smN = sm(hn), smG = sm(gap);
  let h = '';
  for (let v = lo; v <= hi; v += 2) h += `<line x1="${pl}" x2="${W - pr}" y1="${yA(v)}" y2="${yA(v)}" stroke="#e6e2da" stroke-dasharray="3,3"/><text x="${pl - 6}" y="${yA(v) + 4}" text-anchor="end" font-size="${fs - 1}" fill="#5a6577">${v}\u00b0C</text>`;
  const gs = (g1 - g0) > 2.6 ? 1 : 0.5;
  for (let v = g0; v <= g1 + 1e-9; v += gs) h += `<line x1="${pl}" x2="${W - pr}" y1="${yB(v)}" y2="${yB(v)}" stroke="#e6e2da" stroke-dasharray="3,3"/><text x="${pl - 6}" y="${yB(v) + 4}" text-anchor="end" font-size="${fs - 1}" fill="#5a6577">${v.toFixed(1)}\u00b0C</text>`;
  for (let y = xFirst; y <= 2020; y += xStep) h += `<line x1="${xS(y)}" x2="${xS(y)}" y1="${p1t}" y2="${p2b}" stroke="#eee9df"/><text x="${xS(y)}" y="${p2b + 18}" text-anchor="middle" font-size="${fs - 1}" fill="#5a6577">${y}</text>`;
  h += `<text x="${pl}" y="${p1t - 10}" font-size="${fs}" font-weight="700" fill="#1b4965">${narrow ? 'Mean daily maximum and minimum, each year' : 'Mean daily maximum (days) and minimum (nights), each year'}</text>`;
  h += `<text x="${pl}" y="${p2t - 10}" font-size="${fs}" font-weight="700" fill="#1b4965">${narrow ? 'Gap: maximum minus minimum' : 'How far days run ahead of nights (maximum minus minimum)'}</text>`;
  // the 1984 site move
  h += `<line x1="${xS(1984)}" x2="${xS(1984)}" y1="${p1t}" y2="${p2b}" stroke="#7a8699" stroke-width="1" stroke-dasharray="1,3"/><text x="${xS(1984) - 4}" y="${p1b - 5}" text-anchor="end" font-size="${fs - 1}" fill="#5a6577">1984: College site moved</text>`;
  if (useCet) {
    h += `<polyline fill="none" stroke="${MM_HOT}" stroke-width="1.5" stroke-dasharray="6,4" opacity="0.8" points="${poly(cx, yA)}"/>`;
    h += `<polyline fill="none" stroke="${MM_COLD}" stroke-width="1.5" stroke-dasharray="6,4" opacity="0.8" points="${poly(cn, yA)}"/>`;
  }
  h += `<polyline fill="none" stroke="${MM_HOT}" stroke-width="1" opacity="0.45" points="${poly(hx, yA)}"/><polyline fill="none" stroke="${MM_COLD}" stroke-width="1" opacity="0.45" points="${poly(hn, yA)}"/>`;
  h += `<polyline fill="none" stroke="${MM_HOT}" stroke-width="3" points="${poly(smH, yA)}"/><polyline fill="none" stroke="${MM_COLD}" stroke-width="3" points="${poly(smN, yA)}"/>`;
  for (const [y, v] of tx) h += `<circle cx="${xS(y).toFixed(1)}" cy="${yA(v).toFixed(1)}" r="${r}" fill="#fff" stroke="${MM_HOT}" stroke-width="1.1"/>`;
  for (const [y, v] of tn) h += `<circle cx="${xS(y).toFixed(1)}" cy="${yA(v).toFixed(1)}" r="${r}" fill="#fff" stroke="${MM_COLD}" stroke-width="1.1"/>`;
  if (useCet) h += `<polyline fill="none" stroke="${MM_GREY}" stroke-width="1.5" stroke-dasharray="6,4" points="${poly(cgap, yB)}"/>`;
  h += `<polyline fill="none" stroke="${MM_GAP}" stroke-width="1" opacity="0.4" points="${poly(gap, yB)}"/><polyline fill="none" stroke="${MM_GAP}" stroke-width="3" points="${poly(smG, yB)}"/>`;
  // direct labels on the smooth curves
  const lab = (arr, yf, yr, text, c, dy) => { const p = arr.find(q => q[0] === yr); return `<text x="${xS(yr)}" y="${yf(p[1]) + dy}" font-size="${fs}" font-weight="700" fill="${c}" text-anchor="middle" stroke="#fff" stroke-width="3" paint-order="stroke">${text}</text>`; };
  h += lab(smH, yA, narrow ? 1915 : 1905, 'Days (maximum)', MM_HOT, -22) + lab(smN, yA, narrow ? 1915 : 1905, 'Nights (minimum)', MM_COLD, 26) + lab(smG, yB, narrow ? 1915 : 1905, 'Gap', MM_GAP, 30);
  h += `<line id="mmHover" x1="0" x2="0" y1="${p1t}" y2="${p2b}" stroke="#1b4965" stroke-width="1" opacity="0"/>`;
  h += `<rect id="mmCatch" x="${pl}" y="${p1t}" width="${W - pl - pr}" height="${p2b - p1t}" fill="transparent" style="cursor:crosshair"/>`;
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  svg.innerHTML = h;
  const at = (arr, y) => { const p = arr.find(q => q[0] === y); return p ? p[1] : null; };
  const f1 = v => v === null ? '\u2014' : v.toFixed(2) + ' \u00b0C';
  const hov = svg.querySelector('#mmHover'), catcher = svg.querySelector('#mmCatch');
  const move = e => {
    const r = svg.getBoundingClientRect(), xs = (e.clientX - r.left) * W / r.width;
    const y = Math.max(y0, Math.min(y1, Math.round(y0 + (xs - pl) / (W - pl - pr) * (y1 - y0))));
    hov.setAttribute('x1', xS(y)); hov.setAttribute('x2', xS(y)); hov.setAttribute('opacity', 0.5);
    const g = at(gap, y), hxv = at(hx, y), hnv = at(hn, y), txv = at(tx, y), tnv = at(tn, y), cxv = at(cx, y), cnv = at(cn, y);
    let t = `<strong>${y}</strong>`;
    if (txv !== null) t += `<br>College series (${usePre ? 'old-site datum' : 'as measured, or grid adjusted to College'}): max ${f1(txv)}, min ${f1(tnv)}`;
    if (hxv !== null) t += `<br>HadUK-Grid cell: max ${f1(hxv)}, min ${f1(hnv)}, gap ${f1(g)}`;
    if (useCet && cxv !== null) t += `<br>Central England: max ${f1(cxv)}, min ${f1(cnv)}`;
    showTip(e, t);
  };
  catcher.addEventListener('mousemove', move);
  catcher.addEventListener('mouseleave', () => { hov.setAttribute('opacity', 0); hideTip(); });
  const sw = (c, t, dash, w, dot) => dot
    ? `<span class="legend-item"><span class="swatch" style="background:#fff;border:2px solid ${c};border-radius:50%"></span>${t}</span>`
    : `<span class="legend-item"><span class="lsw" style="border-top:${w || 3}px ${dash || 'solid'} ${c}"></span>${t}</span>`;
  let lg = sw(MM_HOT, 'Days: mean daily maximum, smooth curve', 'solid', 4) + sw(MM_COLD, 'Nights: mean daily minimum, smooth curve', 'solid', 4)
    + sw(MM_HOT, 'Days, each year (Met Office grid cell at the College)', 'solid', 1) + sw(MM_COLD, 'Nights, each year (Met Office grid cell at the College)', 'solid', 1)
    + sw(MM_HOT, 'Days, College thermometers to 1993 then grid adjusted to the College', '', 0, true) + sw(MM_COLD, 'Nights, same series', '', 0, true)
    + sw(MM_GAP, 'Gap between day and night, smooth curve', 'solid', 4) + sw(MM_GAP, 'Gap, each year (grid cell)', 'solid', 1);
  if (useCet) lg += sw(MM_HOT, 'Central England (HadCET) maximum', 'dashed', 2) + sw(MM_COLD, 'Central England (HadCET) minimum', 'dashed', 2) + sw(MM_GREY, 'Central England gap', 'dashed', 2);
  document.getElementById('legendMaxMin').innerHTML = lg;
}
function renderMaxMinTables() {
  const S = DATA.mm.stats, f = (v, d = 2) => (v >= 0 ? '+' : '\u2212') + Math.abs(v).toFixed(d);
  const per = (name) => Object.entries(S.period_means[name]).filter(([k]) => ['1884-1913', '1878-1907', '1921-1950', '1951-1980', '1981-2010', '1996-2025'].includes(k))
    .map(([k, v]) => `<tr><td>${k.replace('-', '\u2013')}</td><td class="num">${v.tmax.toFixed(2)}</td><td class="num">${v.tmin.toFixed(2)}</td><td class="num">${(v.tmax - v.tmin).toFixed(2)}</td></tr>`).join('');
  const tr = (name) => Object.entries(S.trends_c_per_decade[name]).map(([k, v]) =>
    `<tr><td>${k.replace('-', '\u2013')}</td><td class="num">${f(v.tmax.per_decade, 3)} (${f(v.tmax.ci95_low, 2)} to ${f(v.tmax.ci95_high, 2)})</td><td class="num">${f(v.tmin.per_decade, 3)} (${f(v.tmin.ci95_low, 2)} to ${f(v.tmin.ci95_high, 2)})</td><td class="num">${f(v.dtr.per_decade, 3)}</td></tr>`).join('');
  const head = '<thead><tr><th>Period</th><th class="num">Mean max (\u00b0C)</th><th class="num">Mean min (\u00b0C)</th><th class="num">Gap (\u00b0C)</th></tr></thead>';
  const thead = '<thead><tr><th>Years</th><th class="num">Maximum, \u00b0C per decade (95% range)</th><th class="num">Minimum, \u00b0C per decade (95% range)</th><th class="num">Gap, \u00b0C per decade</th></tr></thead>';
  const eras = Object.entries(S.college_minus_haduk_by_era).filter(([, v]) => v).map(([k, v]) => `<tr><td>${k}</td><td class="num">${v.n_years}</td><td class="num">${f(v.tmax)}</td><td class="num">${f(v.tmin)}</td></tr>`).join('');
  const ov = S.overlap_stats;
  document.getElementById('mmTable').innerHTML =
    `<h4 style="margin:0.6rem 0 0.2rem">Thirty-year means, Marlborough grid cell (HadUK-Grid)</h4><div class="table-wrap"><table class="data">${head}<tbody>${per('haduk_cell')}</tbody></table></div>`
    + `<h4 style="margin:0.6rem 0 0.2rem">Thirty-year means, central England (HadCET, national check)</h4><div class="table-wrap"><table class="data">${head}<tbody>${per('hadcet')}</tbody></table></div>`
    + `<h4 style="margin:0.6rem 0 0.2rem">Straight-line trends, Marlborough grid cell</h4><div class="table-wrap"><table class="data">${thead}<tbody>${tr('haduk_cell')}</tbody></table></div>`
    + `<h4 style="margin:0.6rem 0 0.2rem">Straight-line trends, central England (HadCET)</h4><div class="table-wrap"><table class="data">${thead}<tbody>${tr('hadcet')}</tbody></table></div>`
    + `<h4 style="margin:0.6rem 0 0.2rem">College thermometers minus the grid cell, by period</h4><div class="table-wrap"><table class="data"><thead><tr><th>Period</th><th class="num">Years</th><th class="num">Max (\u00b0C)</th><th class="num">Min (\u00b0C)</th></tr></thead><tbody>${eras}</tbody></table></div>`
    + `<p style="color:var(--muted);margin:0.5rem 0 0">The 1984 site move: after 1984 the College readings sit ${f(ov.tmax.step_after_1984_c)} \u00b0C (maximum) and ${f(ov.tmin.step_after_1984_c)} \u00b0C (minimum) higher against the grid cell than before, so the box above can remove that step. Grid values before 1994 used the College readings, so this is a consistency check rather than an independent test. Before 1921 the readings were not made in a Stevenson screen and are not adjusted. Files: <a href="__GH__data/marlborough_maxmin_annual_1865_2025.csv" target="_blank" rel="noopener">marlborough_maxmin_annual_1865_2025.csv</a>, <a href="__GH__data/marlborough_maxmin_summary.json" target="_blank" rel="noopener">marlborough_maxmin_summary.json</a>; figure: <a href="__GH__charts/fig10_marlborough_max_min.png" target="_blank" rel="noopener">fig10</a>. Method: <a href="methods.html">METHODS.md</a>.</p>`;
}

function renderExplorer() {
  const y1 = Math.max(1865, Math.min(__LASTM1__, +document.getElementById('yrStart').value || 1865));
  const y2 = Math.max(y1+1, Math.min(__LAST__, +document.getElementById('yrEnd').value || __LAST__));
  const showWmo = document.getElementById('chkWmo30').checked;
  const view = document.getElementById('trendView').value;
  const showCO2 = view === 'co2';
  const showHC = document.getElementById('chkHadCET').checked;
  const showTr = view !== 'none';
  const sub = DATA.master.filter(d => d.y >= y1 && d.y <= y2);
  const tPts = sub.filter(d => d.tp !== null).map(d => [d.y, d.tp]);
  const rPts = sub.filter(d => d.r !== null).map(d => [d.y, d.r]);
  const cPts = showCO2 ? TS.year.map((yy, i) => [yy, TS.co2_ppm[i]]).filter(p => p[0] >= y1 && p[0] <= y2) : [];
  const tFit = ols(tPts);
  const rFit = ols(rPts);
  const cFit = ols(cPts);

  const tSorted = [...sub.filter(d => d.tp !== null)].sort((a,b) => a.tp - b.tp);
  const rSorted = [...sub.filter(d => d.r !== null)].sort((a,b) => a.r - b.r);
  const cold = tSorted[0], warm = tSorted[tSorted.length-1];
  const dry = rSorted[0], wet = rSorted[rSorted.length-1];

  document.getElementById('liveStats').innerHTML = `
    <div class="stat-box"><div class="s-lbl">Selected Span</div><div class="s-val">${y1}–${y2} (${y2-y1+1} yrs)</div></div>
    <div class="stat-box" style="border-color:var(--crimson)"><div class="s-lbl">Temp Linear Rate (n=${tPts.length})</div><div class="s-val">${tFit ? (tFit.m*10>=0?'+':'')+(tFit.m*10).toFixed(3)+' °C/dec' : '—'}</div></div>
    <div class="stat-box"><div class="s-lbl">Mean Temp / Extremes</div><div class="s-val">${tFit ? tFit.meanY.toFixed(2)+'°C' : '—'}</div><div style="font-size:0.74rem;color:var(--muted)">${cold?cold.y+' ('+cold.tp+'°C)':''} · ${warm?warm.y+' ('+warm.tp+'°C)':''}</div></div>
        <div class="stat-box" style="border-color:var(--teal)"><div class="s-lbl">Rain Mean / Trend</div><div class="s-val">${rFit ? rFit.meanY.toFixed(0)+' mm' : '—'}</div><div style="font-size:0.74rem;color:var(--muted)">${rFit ? (rFit.m*10>=0?'+':'')+(rFit.m*10).toFixed(1)+' mm/dec' : ''} · ${dry?dry.y+' ('+dry.r+'mm)':''}</div></div>
  `;

  // Render Temperature SVG
  const svgT = document.getElementById('svgTemp');
  const frameW = (svgT.parentElement && svgT.parentElement.clientWidth) || 1120;
  const narrowChart = frameW < 700;
  const W = narrowChart ? Math.max(300, Math.floor(frameW)) : 1120;
  const H = narrowChart ? 280 : 330;
  const pad = narrowChart ? {l:42, r: showCO2 ? 36 : 14, t:14, b:32} : {l:54, r:56, t:18, b:36};
  const axisFs = narrowChart ? 10 : 11;
  const pw = W-pad.l-pad.r, ph = H-pad.t-pad.b;
  svgT.setAttribute('viewBox', `0 0 ${W} ${H}`);
  const xS = y => pad.l + ((y - y1) / Math.max(1, y2 - y1)) * pw;
  const tVals = [];
  for (const d of sub) {
    if (d.tp !== null) tVals.push(d.tp);
    if (showHC && d.hc !== null) tVals.push(d.hc + OFF);
  }
  let minT = Math.min.apply(null, tVals);
  let maxT = Math.max.apply(null, tVals);
  minT = Math.floor((minT - 0.08) * 10) / 10;
  maxT = Math.ceil((maxT + 0.08) * 10) / 10;
  if (maxT - minT < 2) { minT -= 0.5; maxT += 0.5; }
  const yS = v => pad.t + (1 - (v - minT)/(maxT - minT)) * ph;
  const yCO2 = v => pad.t + (1 - (v - 275)/(445 - 275)) * ph;

  let htmlT = '';
  const tTick = (maxT - minT) > 3.2 ? 0.5 : 0.5;
  for (let tv = Math.ceil(minT * 2) / 2; tv <= maxT + 1e-9; tv += tTick) {
    const yy = yS(tv);
    htmlT += `<line x1="${pad.l}" x2="${W-pad.r}" y1="${yy}" y2="${yy}" stroke="#e6e2da" stroke-dasharray="3,3"/>`;
    htmlT += `<text x="${pad.l-8}" y="${yy+4}" text-anchor="end" font-size="${axisFs}" fill="#3f4a5a">${tv.toFixed(1)}°C</text>`;
  }
  const stepX = narrowChart ? ((y2-y1) > 80 ? 40 : ((y2-y1) > 35 ? 20 : 10)) : ((y2-y1) > 80 ? 20 : ((y2-y1) > 35 ? 10 : 5));
  for (let yr = Math.ceil(y1/stepX)*stepX; yr <= y2; yr += stepX) {
    const xx = xS(yr);
    htmlT += `<line x1="${xx}" x2="${xx}" y1="${pad.t}" y2="${H-pad.b}" stroke="#efece6"/>`;
    htmlT += `<text x="${xx}" y="${H-12}" text-anchor="middle" font-size="${axisFs}" fill="#3f4a5a">${yr}</text>`;
  }

  // Atmospheric CO2 background curve + right axis
  if (showCO2 && cPts.length > 1) {
    const cStr = cPts.map(([yr,v]) => `${xS(yr).toFixed(1)},${yCO2(v).toFixed(1)}`).join(' ');
    htmlT += `<polyline fill="none" stroke="#6c757d" stroke-width="2" stroke-dasharray="3,3" opacity="0.85" points="${cStr}"/>`;
    for (let cv = 280; cv <= 440; cv += 40) {
      const yy = yCO2(cv);
      htmlT += `<text x="${W-pad.r+7}" y="${yy+4}" text-anchor="start" font-size="10.5" fill="#6c757d">${cv} ppm</text>`;
    }
  }

  // HadCET envelope
  if (showHC) {
    const hcPts = sub.filter(d => d.hc !== null).map(d => `${xS(d.y).toFixed(1)},${yS(d.hc + OFF).toFixed(1)}`).join(' ');
    htmlT += `<polyline fill="none" stroke="#b0b8c1" stroke-width="1.3" opacity="0.75" points="${hcPts}"/>`;
  }

  // Contiguous segments colored by source
  let seg = [];
  const flushSeg = () => {
    if (seg.length > 1) {
      const col = srcColor(seg[0].ts);
      const pts = seg.map(d => `${xS(d.y).toFixed(1)},${yS(d.tp).toFixed(1)}`).join(' ');
      htmlT += `<polyline fill="none" stroke="${col}" stroke-width="1.7" opacity="0.82" points="${pts}"/>`;
    }
    seg = [];
  };
  for (const d of sub) {
    if (d.tp === null) { flushSeg(); continue; }
    if (seg.length && (d.y !== seg[seg.length-1].y + 1 || srcColor(d.ts) !== srcColor(seg[0].ts))) {
      const prev = seg[seg.length-1];
      flushSeg();
      if (d.y === prev.y + 1) seg.push(prev);
    }
    seg.push(d);
  }
  flushSeg();

  // Trailing 30-Year WMO Normal curve
  if (showWmo) {
    const byY = {};
    for (const d of DATA.master) if (d.tp !== null) byY[d.y] = d.tp;
    const wmoPts = [];
    for (let yr = Math.max(1894, y1); yr <= y2; yr++) {
      let s=0, c=0;
      for (let k=yr-29; k<=yr; k++) if (byY[k]!==undefined) { s+=byY[k]; c++; }
      if (c >= 18) wmoPts.push(`${xS(yr).toFixed(1)},${yS(s/c).toFixed(1)}`);
    }
    if (wmoPts.length > 1) {
      htmlT += `<polyline fill="none" stroke="#16384f" stroke-width="3.2" points="${wmoPts.join(' ')}"/>`;
    }
  }

  htmlT += drawTrendView(view, y1, y2, xS, yS, sub, tFit);
  renderTvNotes(view);
  renderLegend(view, showHC, showWmo, document.getElementById('chkTvCet').checked);

  for (const d of sub) {
    if (d.tp === null) continue;
    const cx = xS(d.y), cy = yS(d.tp), col = srcColor(d.ts);
    htmlT += `<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="3.3" fill="${col}" stroke="#fff" stroke-width="0.9" class="pt-t" data-y="${d.y}" style="cursor:pointer"/>`;
  }
  svgT.innerHTML = htmlT;
  svgT.querySelectorAll('.pt-t').forEach(el => {
    const d = DATA.master.find(r => r.y === +el.dataset.y);
    const tipT = e => showTip(e, `<strong>${d.y} — Marlborough Temperature</strong><br>Annual mean: <strong>${d.tp.toFixed(2)}°C</strong> · HadCET: ${d.hc!==null?d.hc.toFixed(2)+'°C':'—'}<br><span style="color:#cbd5e0">${d.ts}</span>${d.n?'<br><em style="color:#f4d58d">'+d.n+'</em>':''}`);
    el.addEventListener('mousemove', tipT);
    el.addEventListener('click', tipT);
    el.addEventListener('mouseleave', hideTip);
  });

  // Render Rainfall SVG
  const svgR = document.getElementById('svgRain');
  const HR = narrowChart ? 230 : 270, phR = HR-pad.t-pad.b;
  svgR.setAttribute('viewBox', `0 0 ${W} ${HR}`);
  const maxR = 1220;
  const yR = v => pad.t + (1 - v/maxR) * phR;
  let htmlR = '';
  for (let rv = 200; rv <= 1200; rv += 200) {
    const yy = yR(rv);
    htmlR += `<line x1="${pad.l}" x2="${W-pad.r}" y1="${yy}" y2="${yy}" stroke="#e6e2da" stroke-dasharray="3,3"/>`;
    htmlR += `<text x="${pad.l-8}" y="${yy+4}" text-anchor="end" font-size="${axisFs}" fill="#3f4a5a">${rv} mm</text>`;
  }
  const bw = Math.max(2.2, (pw / Math.max(1, y2-y1+1)) * 0.78);
  for (const d of sub) {
    if (d.r === null) continue;
    const x = xS(d.y) - bw/2, y = yR(d.r), h = (HR - pad.b) - y;
    const col = d.y<=1883 ? '#1b4965' : (d.y<=1920 ? '#7b2cbf' : (d.y<=1993 ? '#0a9396' : '#d1495b'));
    htmlR += `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${bw.toFixed(1)}" height="${h.toFixed(1)}" fill="${col}" opacity="0.88" class="bar-r" data-y="${d.y}" style="cursor:pointer"/>`;
  }
  if (showTr && rFit) {
    htmlR += `<line x1="${xS(y1)}" y1="${yR(rFit.b + rFit.m*y1)}" x2="${xS(y2)}" y2="${yR(rFit.b + rFit.m*y2)}" stroke="#9b2226" stroke-width="2" stroke-dasharray="6,4"/>`;
  }
  for (let yr = Math.ceil(y1/stepX)*stepX; yr <= y2; yr += stepX) {
    htmlR += `<text x="${xS(yr)}" y="${HR-12}" text-anchor="middle" font-size="${axisFs}" fill="#3f4a5a">${yr}</text>`;
  }
  svgR.innerHTML = htmlR;
  svgR.querySelectorAll('.bar-r').forEach(el => {
    const d = DATA.master.find(r => r.y === +el.dataset.y);
    const tipR = e => showTip(e, `<strong>${d.y} — Marlborough Rainfall</strong><br>College-Equivalent: <strong>${d.r.toFixed(1)} mm</strong> (${(d.r/25.4).toFixed(2)} in)<br>HadSEEP Ref: ${d.hs!==null?d.hs.toFixed(0)+' mm':'—'}<br><span style="color:#cbd5e0">${d.rs}</span>${d.n?'<br><em style="color:#f4d58d">'+d.n+'</em>':''}`);
    el.addEventListener('mousemove', tipR);
    el.addEventListener('click', tipR);
    el.addEventListener('mouseleave', hideTip);
  });
}

document.querySelectorAll('#tab-explorer .pill').forEach(b => {
  b.addEventListener('click', () => {
    document.querySelectorAll('#tab-explorer .pill').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    const [a,c] = b.dataset.range.split(',').map(Number);
    document.getElementById('yrStart').value = a;
    document.getElementById('yrEnd').value = c;
    renderExplorer();
  });
});
['yrStart','yrEnd','chkWmo30','chkHadCET','trendView','chkTvCet'].forEach(id => document.getElementById(id).addEventListener('change', renderExplorer));
let explorerNarrow = ((document.getElementById('svgTemp').parentElement || {}).clientWidth || 1120) < 700;
window.addEventListener('resize', () => {
  const n = ((document.getElementById('svgTemp').parentElement || {}).clientWidth || 1120) < 700;
  if (n !== explorerNarrow) { explorerNarrow = n; renderExplorer(); }
});

// =========================================================================
// TAB 2: WANHM 1954-1978 HEATMAP
// =========================================================================
let hmVar = 't';
const COLOR_MAP = {
  t: {'-3':'#1d4e89','-2':'#468faf','-1':'#a9d6e5','0':'#f1efe9','1':'#f9c784','2':'#e76f51','3':'#9b2226'},
  r: {'-3':'#a45a1e','-2':'#d4a373','-1':'#faedcd','0':'#f1efe9','1':'#a8dadc','2':'#2a9d8f','3':'#1b4965'},
  s: {'-3':'#4a4e69','-2':'#727796','-1':'#c9ccd5','0':'#f1efe9','1':'#ffe599','2':'#f4a261','3':'#d97706'},
};
const SYM = {'-3':'---','-2':'--','-1':'-','0':'O','1':'+','2':'++','3':'+++'};
const MOS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];

function renderHeatmap() {
  const byYM = {};
  for (const r of DATA.wanham) byYM[r.y + '-' + r.m] = r;
  let h = '<table class="hm"><thead><tr><th>Year</th>';
  for (const m of MOS) h += `<th>${m}</th>`;
  h += '<th>Observer</th></tr></thead><tbody>';
  for (let yr = 1954; yr <= 1978; yr++) {
    const au = yr <= 1965 ? 'Jennings' : 'Rogers';
    h += `<tr><td class="yr">${yr}</td>`;
    for (let m = 1; m <= 12; m++) {
      const rec = byYM[yr + '-' + m];
      const v = rec ? rec[hmVar] : null;
      const bg = v !== null ? COLOR_MAP[hmVar][String(v)] : '#eee';
      const fg = (v !== null && Math.abs(v) >= 2) ? '#fff' : '#1b2430';
      h += `<td class="cell" style="background:${bg};color:${fg}" data-y="${yr}" data-m="${m}">${v!==null?SYM[String(v)]:'·'}</td>`;
    }
    h += `<td style="color:var(--muted);padding-left:0.5rem;font-size:0.74rem">${au}</td></tr>`;
  }
  h += '</tbody></table>';
  const wrap = document.getElementById('hmWrap');
  wrap.innerHTML = h;
  wrap.querySelectorAll('td.cell').forEach(td => {
    td.addEventListener('click', () => {
      const y = +td.dataset.y, m = +td.dataset.m;
      const rec = byYM[y + '-' + m];
      const pr = DATA.prose[y] || {};
      const mRec = DATA.master.find(r => r.y === y);
      document.getElementById('wanDetail').innerHTML = `
        <h3>${MOS[m-1]} ${y} — WANHM ${pr.vol || ''} (${rec.au || (y<=1965?'R. A. U. Jennings':'T. E. Rogers')})</h3>
        <p style="margin:0 0 0.4rem"><strong>Standardized Anomalies:</strong> Temp <code>${rec.t!==null?SYM[String(rec.t)]:'—'}</code> · Rain <code>${rec.r!==null?SYM[String(rec.r)]:'—'}</code> · Sun <code>${rec.s!==null?SYM[String(rec.s)]:'—'}</code> ${rec.g ? ' · <em>"'+rec.g+'"</em>' : ''}</p>
        <p style="margin:0 0 0.4rem;font-size:0.83rem;color:var(--navy)"><strong>Marlborough College Annual Context (${y}):</strong> Mean Temp ${mRec&&mRec.tp!==null?mRec.tp.toFixed(2)+'°C':'(MIDAS incomplete)'} · Rainfall ${mRec&&mRec.r!==null?mRec.r.toFixed(1)+' mm':'(MIDAS incomplete)'}</p>
        <p style="margin:0;color:#334155;font-size:0.84rem"><strong>Figures mentioned in the report:</strong> ${pr.hl || 'None quoted; see the year-by-year summaries linked below.'}</p>
      `;
    });
  });
}
document.querySelectorAll('#tab-wanham .pill').forEach(b => {
  b.addEventListener('click', () => {
    document.querySelectorAll('#tab-wanham .pill').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    hmVar = b.dataset.var;
    renderHeatmap();
  });
});

// =========================================================================
// TAB 3: PRESTON 1865-1873 PHENOLOGY
// =========================================================================
function doyToLabel(doy) {
  const dt = new Date(2021, 0, Math.round(doy));
  return dt.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' });
}
function renderPrestonMain() {
  const c = DATA.preston_sum.composite_annual, f = DATA.preston_sum.composite_10sp_vs_jfm;
  const svg = document.getElementById('svgPrestonMain');
  if (!svg) return;
  const avail = (svg.parentElement && svg.parentElement.clientWidth) || 1000, narrow = avail < 700;
  const W = narrow ? 360 : 1120, H = narrow ? 430 : 420;
  const pl = narrow ? 52 : 72, pr = narrow ? 16 : 28, pt = narrow ? 28 : 24, pb = narrow ? 58 : 64;
  const fs = narrow ? 11 : 13;
  const pts = c.map(r => ({ y: r.year, x: r.jfm_c, doy: r.composite10_doy }));
  const xs = pts.map(p => p.x), ys = pts.map(p => p.doy);
  const minX = Math.floor(Math.min(...xs) - 0.4), maxX = Math.ceil(Math.max(...xs) + 0.4);
  const minY = Math.floor(Math.min(...ys) - 6), maxY = Math.ceil(Math.max(...ys) + 6);
  const xS = v => pl + (v - minX) / (maxX - minX) * (W - pl - pr);
  const yS = v => pt + (1 - (v - minY) / (maxY - minY)) * (H - pt - pb);
  const fit = ols(pts.map(p => [p.x, p.doy]));
  let h = `<text x="${pl}" y="${narrow ? 16 : 16}" font-size="${fs}" font-weight="700" fill="#1b4965">${narrow ? 'First flowering against January\u2013March temperature' : 'Ten-species spring index against the College January\u2013March mean, 1865\u20131873'}</text>`;
  for (let i = 0; i <= 4; i++) {
    const v = minY + (maxY - minY) * i / 4, yy = yS(v);
    h += `<line x1="${pl}" x2="${W - pr}" y1="${yy}" y2="${yy}" stroke="#e6e2da" stroke-dasharray="3,3"/>`;
    h += `<text x="${pl - 8}" y="${yy + 4}" text-anchor="end" font-size="${fs - 1}" fill="#5a6577">${doyToLabel(v)}</text>`;
  }
  const xStep = narrow ? 1 : 0.5;
  for (let xv = Math.ceil(minX); xv <= maxX + 1e-9; xv += 1) {
    const xx = xS(xv);
    h += `<line x1="${xx}" x2="${xx}" y1="${pt}" y2="${H - pb}" stroke="#eee9df"/>`;
    h += `<text x="${xx}" y="${H - pb + 18}" text-anchor="middle" font-size="${fs - 1}" fill="#5a6577">${xv}\u00b0C</text>`;
  }
  h += `<text x="${pl + (W - pl - pr) / 2}" y="${H - 14}" text-anchor="middle" font-size="${fs}" font-weight="700" fill="#1b2430">January\u2013March mean temperature at the College (\u00b0C)</text>`;
  if (fit) h += `<line x1="${xS(minX)}" y1="${yS(fit.b + fit.m * minX)}" x2="${xS(maxX)}" y2="${yS(fit.b + fit.m * maxX)}" stroke="#1b4965" stroke-width="2.4"/>`;
  for (const p of pts) {
    const cx = xS(p.x), cy = yS(p.doy);
    const col = p.x < (minX + maxX) / 2 ? '#1e6091' : '#ca6702';
    const dy = (p.y === 1867 || p.y === 1871 || p.y === 1868) ? 16 : -12;
    h += `<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${narrow ? 5 : 7}" fill="${col}" stroke="#fff" stroke-width="1.3"/>`;
    h += `<text x="${cx.toFixed(1)}" y="${(cy + dy).toFixed(1)}" text-anchor="middle" font-size="${fs - 1}" font-weight="700" fill="#1b2430">${p.y}</text>`;
  }
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  svg.innerHTML = h;
  const catcher = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
  catcher.setAttribute('x', pl); catcher.setAttribute('y', pt);
  catcher.setAttribute('width', W - pl - pr); catcher.setAttribute('height', H - pt - pb);
  catcher.setAttribute('fill', 'transparent'); catcher.style.cursor = 'crosshair';
  svg.appendChild(catcher);
  catcher.addEventListener('mousemove', e => {
    const r = svg.getBoundingClientRect(), x = (e.clientX - r.left) * W / r.width, y = (e.clientY - r.top) * H / r.height;
    let best = pts[0], bd = 1e9;
    for (const p of pts) { const d = (xS(p.x) - x) ** 2 + (yS(p.doy) - y) ** 2; if (d < bd) { bd = d; best = p; } }
    showTip(e, `<strong>${best.y}</strong><br>January\u2013March mean ${best.x.toFixed(2)} \u00b0C<br>10-species mean first flowering: ${doyToLabel(best.doy)} (day ${best.doy.toFixed(1)})`);
  });
  catcher.addEventListener('mouseleave', hideTip);
  const sw = (c, t, line) => line
    ? `<span class="legend-item"><span class="lsw" style="border-top:3px solid ${c}"></span>${t}</span>`
    : `<span class="legend-item"><span class="swatch" style="background:${c};border-radius:50%"></span>${t}</span>`;
  document.getElementById('legendPrestonMain').innerHTML =
    sw('#1e6091', 'A cooler January\u2013March (each year)') +
    sw('#ca6702', 'A warmer January\u2013March (each year)') +
    sw('#1b4965', 'Fitted line: about seven days earlier for each extra degree', true);
}
let prestonMainNarrow = null;
window.addEventListener('resize', () => {
  const el = document.getElementById('svgPrestonMain');
  if (!el || !el.parentElement) return;
  const n = el.parentElement.clientWidth < 700;
  if (n !== prestonMainNarrow) { prestonMainNarrow = n; renderPrestonMain(); }
});

// ---- All 124 Preston species ----
const P124 = DATA.p124;
const P124_BY = Object.fromEntries(P124.map(s => [s.n, s]));
const minus = v => (v < 0 ? '\u2212' : '') + Math.abs(v).toFixed(1);
const earlierTxt = k => k <= 0 ? `${Math.abs(k).toFixed(1)} days earlier` : `${k.toFixed(1)} days later`;
const rangeTxt = (lo, hi) => { const a = -hi, b = -lo; return a < 0 ? `${Math.abs(a).toFixed(1)} days later to ${b.toFixed(1)} earlier` : `${a.toFixed(1)} to ${b.toFixed(1)} days earlier`; };
const rFmt = r => (r < 0 ? '\u2212' : '') + Math.abs(r).toFixed(2);
function escH(t) { return String(t).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }

function renderSens() {
  const svg = document.getElementById('svgSens');
  if (!svg) return;
  const avail = (svg.parentElement && svg.parentElement.clientWidth) || 1000, narrow = avail < 700;
  const W = narrow ? 360 : 1120, H = narrow ? 470 : 460;
  const pl = narrow ? 40 : 64, pr = narrow ? 12 : 30, pt = narrow ? 44 : 40, pb = narrow ? 60 : 62;
  const fs = narrow ? 11 : 13;
  const x0 = 1, x1 = 182;              // 1 Jan to 1 Jul
  const yMin = -6, yMax = 16;          // days earlier per degree (positive = earlier)
  const xS = v => pl + (v - x0) / (x1 - x0) * (W - pl - pr);
  const yS = v => pt + (1 - (v - yMin) / (yMax - yMin)) * (H - pt - pb);
  const MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul'], MST = [1,32,60,91,121,152,182];
  let h = `<text x="${narrow ? 4 : pl}" y="16" font-size="${fs}" font-weight="700" fill="#1b4965">${narrow ? 'How far each plant moved for one degree warmer' : 'How many days earlier each of Preston\u2019s 124 plants flowered for each extra degree, by its usual flowering date'}</text>`;
  h += `<text x="${narrow ? 4 : pl}" y="${narrow ? 32 : 32}" font-size="${fs - 2}" fill="#5a6577">${narrow ? 'Marlborough 1865\u201373 \u00b7 one dot per plant' : 'Marlborough College, 1865\u20131873 \u00b7 one dot per plant \u00b7 temperature of the 60 days before its usual date'}</text>`;
  for (let v = yMin; v <= yMax; v += 2) {
    const yy = yS(v);
    h += `<line x1="${pl}" x2="${W - pr}" y1="${yy}" y2="${yy}" stroke="${v === 0 ? '#5a6577' : '#e6e2da'}" ${v === 0 ? 'stroke-width="1.4"' : 'stroke-dasharray="3,3"'}/>`;
    if (!narrow || v % 4 === 0) h += `<text x="${pl - 6}" y="${yy + 4}" text-anchor="end" font-size="${fs - 1}" fill="#5a6577">${v}</text>`;
  }
  h += `<text x="${pl + 6}" y="${yS(0) + 15}" font-size="${fs - 2}" fill="#5a6577">${narrow ? 'no change' : 'no change with temperature'}</text>`;
  h += `<text x="${pl + 6}" y="${yS(-4.2)}" font-size="${fs - 2}" fill="#5a6577">${narrow ? 'later when warmer' : 'flowered later when warmer'}</text>`;
  for (let i = 0; i < MON.length; i++) {
    const xx = xS(MST[i]);
    h += `<line x1="${xx}" x2="${xx}" y1="${pt}" y2="${H - pb}" stroke="#eee9df"/>`;
    if (i < MON.length - 1) h += `<text x="${xS(MST[i] + 14)}" y="${H - pb + 18}" text-anchor="middle" font-size="${fs - 1}" fill="#5a6577">${MON[i]}</text>`;
  }
  h += `<text x="${pl + (W - pl - pr) / 2}" y="${H - 14}" text-anchor="middle" font-size="${fs}" font-weight="700" fill="#1b2430">${narrow ? 'Usual first-flowering date' : 'Usual first-flowering date (nine-year average)'}</text>`;
  h += `<text transform="translate(${narrow ? 11 : 16},${pt + (H - pt - pb) / 2}) rotate(-90)" text-anchor="middle" font-size="${fs}" font-weight="700" fill="#1b2430">${narrow ? 'Days earlier per +1 \u00b0C' : 'Days earlier for each +1 \u00b0C'}</text>`;
  // running median (45-day window)
  const pts = P124.map(s => ({ s, x: s.md, y: -s.k }));
  let path = '';
  for (let d = 20; d <= 175; d += 5) {
    const w = pts.filter(p => Math.abs(p.x - d) <= 22).map(p => p.y).sort((a, b) => a - b);
    if (w.length < 6) continue;
    const med = w.length % 2 ? w[(w.length - 1) / 2] : (w[w.length / 2 - 1] + w[w.length / 2]) / 2;
    path += (path ? 'L' : 'M') + xS(d).toFixed(1) + ',' + yS(med).toFixed(1);
  }
  h += `<path d="${path}" fill="none" stroke="#ca6702" stroke-width="${narrow ? 3 : 4}" stroke-linecap="round" opacity="0.9"/>`;
  for (const p of pts) {
    const sig = p.s.p < 0.05;
    const cx = xS(p.x), cy = yS(Math.max(yMin, Math.min(yMax, p.y)));
    h += `<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${narrow ? 3.6 : 5}" fill="${sig ? '#1b4965' : '#fff'}" stroke="${sig ? '#fff' : '#5f86a3'}" stroke-width="${sig ? 0.9 : 1.6}"/>`;
  }
  const LBL = narrow ? { 109: [6, -10], 68: [-8, -12], 81: [6, -10] } : { 109: [8, -10], 68: [-10, -12], 46: [8, -10], 110: [8, -10], 50: [10, -16], 60: [8, -12], 81: [8, -10], 70: [10, -14], 36: [8, -10] };
  for (const [n, [dx, dy]] of Object.entries(LBL)) {
    const s = P124_BY[n]; if (!s) continue;
    const cx = xS(s.md), cy = yS(Math.max(yMin, Math.min(yMax, -s.k)));
    h += `<text x="${(cx + dx).toFixed(1)}" y="${(cy + dy).toFixed(1)}" text-anchor="${dx < 0 ? 'end' : 'start'}" font-size="${fs - 1}" font-weight="600" fill="#1b2430" stroke="#fff" stroke-width="3" paint-order="stroke">${escH(s.com.split('.')[0])}</text>`;
  }
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  svg.innerHTML = h;
  const catcher = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
  catcher.setAttribute('x', pl); catcher.setAttribute('y', pt);
  catcher.setAttribute('width', W - pl - pr); catcher.setAttribute('height', H - pt - pb);
  catcher.setAttribute('fill', 'transparent'); catcher.style.cursor = 'pointer';
  svg.appendChild(catcher);
  const nearest = e => {
    const r = svg.getBoundingClientRect(), x = (e.clientX - r.left) * W / r.width, y = (e.clientY - r.top) * H / r.height;
    let best = null, bd = 1e9;
    for (const p of pts) { const d = (xS(p.x) - x) ** 2 + (yS(p.y) - y) ** 2; if (d < bd) { bd = d; best = p; } }
    return best;
  };
  catcher.addEventListener('mousemove', e => {
    const b = nearest(e).s;
    showTip(e, `<strong>${escH(b.com)}</strong> <em>${escH(b.lat)}</em><br>Usually first flowers ${b.ml}<br>${earlierTxt(b.k)} per +1\u00a0\u00b0C (95% range ${rangeTxt(b.lo, b.hi)})<br>r = ${rFmt(b.r)} over ${b.ny} years${b.p < 0.05 ? ' \u00b7 clear link' : ''}<br><span style="color:#5a6577">Click to open in the explorer</span>`);
  });
  catcher.addEventListener('mouseleave', hideTip);
  catcher.addEventListener('click', e => { const b = nearest(e).s; hideTip(); openP124(b.n); });
  const sw = (c, t, kind) => kind === 'line'
    ? `<span class="legend-item"><span class="lsw" style="border-top:4px solid ${c}"></span>${t}</span>`
    : `<span class="legend-item"><span class="swatch" style="background:${kind === 'open' ? '#fff' : c};border:1.6px solid ${c};border-radius:50%"></span>${t}</span>`;
  document.getElementById('legendSens').innerHTML =
    sw('#1b4965', 'Plant with a clear link to temperature in nine years (p < 0.05)') +
    sw('#5f86a3', 'Plant where nine years are too few to be sure', 'open') +
    sw('#ca6702', 'Typical plant at that time of year (running median)', 'line');
}
let sensNarrow = null;
window.addEventListener('resize', () => {
  const el = document.getElementById('svgSens');
  if (!el || !el.parentElement) return;
  const n = el.parentElement.clientWidth < 700;
  if (n !== sensNarrow) { sensNarrow = n; renderSens(); }
});

// Sortable, searchable table
const P124_COLS = [
  { k: 'n', t: 'No.', num: true, cls: 'hide-sm', v: s => s.n },
  { k: 'com', t: 'Plant', v: s => s.com, html: s => `<strong>${escH(s.com)}</strong><span class="lat">${escH(s.lat)}${s.mod && s.mod.toLowerCase() !== s.lat.toLowerCase().replace('\u00e6', 'ae') ? ' \u2192 ' + escH(s.mod) : ''}</span>` },
  { k: 'md', t: 'Usual date', num: true, v: s => s.md, html: s => s.ml },
  { k: 'rg', t: 'Spread (days)', num: true, cls: 'hide-sm', v: s => s.rg },
  { k: 'k', t: 'Days earlier per \u00b0C', num: true, v: s => -s.k, html: s => `${minus(-s.k)}<span class="bar${s.p < 0.05 ? '' : ' ns'}" style="width:${Math.max(0, Math.min(60, -s.k * 4)).toFixed(0)}px"></span>` },
  { k: 'r', t: 'r', num: true, cls: 'hide-sm', v: s => s.r, html: s => rFmt(s.r) },
  { k: 'pg', t: 'Page', num: true, cls: 'hide-sm', v: s => s.pg, html: s => `<a href="https://archive.org/details/reportmarlborou01unkngoog/page/leaf${s.leaf}/mode/1up" onclick="event.stopPropagation()">p.\u00a0${s.pg}</a>` },
  { k: 'dbt', t: 'Flags', num: true, cls: 'hide-sm', v: s => s.dbt * 10 + s.q, html: s => (s.dbt ? `<span class="badge b-red" title="values flagged as doubtful">${s.dbt} doubtful</span> ` : '') + (s.q ? `<span class="badge" style="background:#eef3f6;color:#1b4965" title="dates Preston marked with a question mark">${s.q}?</span>` : '') },
];
let p124Sort = { k: 'k', dir: -1 }, p124Sel = null;
function p124Rows() {
  const q = (document.getElementById('p124q').value || '').trim().toLowerCase();
  const f = document.getElementById('p124f').value;
  let rows = P124.filter(s => !q || `${s.com} ${s.lat} ${s.mod} ${s.n}`.toLowerCase().includes(q));
  if (f === 'sig') rows = rows.filter(s => s.p < 0.05);
  if (f === 'early') rows = rows.filter(s => s.md < 91);
  if (f === 'apr') rows = rows.filter(s => s.md >= 91 && s.md < 121);
  if (f === 'may') rows = rows.filter(s => s.md >= 121 && s.md < 152);
  if (f === 'jun') rows = rows.filter(s => s.md >= 152);
  if (f === 'flag') rows = rows.filter(s => s.dbt > 0 || s.q > 0);
  const col = P124_COLS.find(c => c.k === p124Sort.k);
  rows.sort((a, b) => { const va = col.v(a), vb = col.v(b); return (va < vb ? -1 : va > vb ? 1 : 0) * p124Sort.dir; });
  return rows;
}
function renderP124Table() {
  const rows = p124Rows();
  const head = '<thead><tr>' + P124_COLS.map(c => `<th class="${c.num ? 'num ' : ''}${c.cls || ''}" data-k="${c.k}" aria-sort="${p124Sort.k === c.k ? (p124Sort.dir > 0 ? 'ascending' : 'descending') : 'none'}" tabindex="0">${c.t}</th>`).join('') + '</tr></thead>';
  const body = '<tbody>' + rows.map(s => `<tr data-n="${s.n}" class="${s.n === p124Sel ? 'sel' : ''}">` + P124_COLS.map(c => `<td class="${c.num ? 'num ' : ''}${c.cls || ''}">${c.html ? c.html(s) : escH(c.v(s))}</td>`).join('') + '</tr>').join('') + '</tbody>';
  const t = document.getElementById('tblP124');
  t.innerHTML = head + body;
  document.getElementById('p124count').textContent = `${rows.length} of 124 plants`;
  t.querySelectorAll('th').forEach(th => {
    const go = () => { const k = th.dataset.k; p124Sort = { k, dir: p124Sort.k === k ? -p124Sort.dir : (k === 'com' || k === 'n' || k === 'md' || k === 'pg' ? 1 : -1) }; renderP124Table(); };
    th.addEventListener('click', go); th.addEventListener('keydown', e => { if (e.key === 'Enter') go(); });
  });
  t.querySelectorAll('tbody tr').forEach(tr => tr.addEventListener('click', () => {
    const sel = document.getElementById('spSelect'); sel.value = tr.dataset.n; renderPreston();
    document.getElementById('p124detail').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }));
}
function openP124(n) {
  showPanel('preston');
  const sel = document.getElementById('spSelect'); sel.value = String(n); renderPreston();
  document.getElementById('p124detail').scrollIntoView({ behavior: 'smooth', block: 'start' });
}
document.querySelectorAll('[data-open="preston"]').forEach(a => a.addEventListener('click', () => showPanel('preston')));

function initPreston() {
  const sel = document.getElementById('spSelect');
  sel.innerHTML = `<option value="COMPOSITE">\u2605 10-species spring index (Jan\u2013Apr flowers)</option>` +
    [...P124].sort((a, b) => a.n - b.n).map(s => `<option value="${s.n}">${s.n}. ${escH(s.com)} (${escH(s.lat)})</option>`).join('');
  sel.addEventListener('change', renderPreston);
  document.getElementById('p124q').addEventListener('input', renderP124Table);
  document.getElementById('p124f').addEventListener('change', renderP124Table);
  renderP124Table();
  renderPreston();
}
function renderPreston() {
  const key = document.getElementById('spSelect').value;
  let pts = [], win = '', title = '', meta = '', rowsHtml = '', note = '';
  if (key === 'COMPOSITE') {
    const c = DATA.preston_sum.composite_annual;
    pts = c.map(r => ({ y: r.year, x: r.jfm_c, doy: r.composite10_doy, lbl: doyToLabel(r.composite10_doy) }));
    const f = DATA.preston_sum.composite_10sp_vs_jfm;
    win = 'January\u2013March';
    title = '10-species spring index against the College January\u2013March mean';
    meta = `${Math.abs(f.slope_days_per_c).toFixed(1)} days earlier per +1 \u00b0C \u00b7 r = ${rFmt(f.r)}`;
    rowsHtml = `<thead><tr><th>Year</th><th class="num">Jan\u2013Mar \u00b0C</th><th>Mean date</th></tr></thead><tbody>` +
      pts.map(p => `<tr><td><strong>${p.y}</strong></td><td class="num">${p.x.toFixed(2)}</td><td>${p.lbl}</td></tr>`).join('') + '</tbody>';
    note = 'The average first-flowering day of ten early and mid-spring plants (snowdrop, hazel, lesser celandine, daffodil, wood anemone, marsh marigold, cowslip, blackthorn, cuckooflower, bluebell).';
    p124Sel = null;
  } else {
    const s = P124_BY[key];
    p124Sel = s.n;
    win = 'the 60 days before ' + s.ml;
    const MO = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
    const dl = md => { if (!md) return ''; const [m, d] = md.split('-').map(Number); return `${d} ${MO[m - 1]}`; };
    pts = s.obs.filter(o => o[1] != null).map(o => ({ y: o[0], x: o[8], doy: o[1], lbl: dl(o[2]) + (o[3] ? ' ?' : '') }));
    title = `${s.com} (${s.lat})`;
    meta = `${earlierTxt(s.k)} per +1 \u00b0C (95% range ${rangeTxt(s.lo, s.hi)}) \u00b7 r = ${rFmt(s.r)} \u00b7 ${s.ny} years \u00b7 rank ${[...P124].sort((a, b) => a.k - b.k).findIndex(x => x.n === s.n) + 1} of 124`;
    rowsHtml = `<thead><tr><th>Year</th><th>First flower</th><th class="num">College \u00b0C</th><th class="num">Preston 6-wk \u00b0F</th><th class="num hide-sm">Rain mm/day</th><th class="num hide-sm">Rainy days</th><th class="hide-sm">Flowering</th></tr></thead><tbody>` +
      s.obs.map(o => `<tr${o[11] ? ` title="${escH(o[12])}"` : ''}><td><strong>${o[0]}</strong></td><td>${o[1] == null ? '\u2014' : dl(o[2]) + (o[3] ? ' ?' : '')}${o[11].includes('doubtful') ? ' <span class="badge b-red">doubtful</span>' : ''}</td><td class="num">${o[8] == null ? '' : o[8].toFixed(1)}</td><td class="num">${o[5] == null ? '' : o[5].toFixed(1)}</td><td class="num hide-sm">${o[6] == null ? '' : o[6].toFixed(1)}</td><td class="num hide-sm">${o[7] == null ? '' : o[7]}</td><td class="hide-sm">${o[9] ? dl(o[9]) + '\u2013' + (o[10] ? dl(o[10]) : '\u2026') : ''}</td></tr>`).join('') + '</tbody>';
    const flagged = s.obs.filter(o => o[11]).map(o => `${o[0]}: ${o[12]}`);
    note = `Modern name: <em>${escH(s.mod)}</em>; source: ${escH(s.msrc)}. Table ${s.n}, <a href="https://archive.org/details/reportmarlborou01unkngoog/page/leaf${s.leaf}/mode/1up">p.\u00a0${s.pg} of the scan</a>. College temperature window: ${escH(s.win)}. ` +
      `Against Preston\u2019s own six-week means the figure is ${earlierTxt(s.k6)} per \u00b0C, but his window moves with the flowering date, so a late year is measured in warmer weather; we use the fixed College window instead.` +
      (flagged.length ? `<br><strong>Flags:</strong> ${escH(flagged.join(' \u00b7 '))}` : '') + ' \u201c?\u201d marks a date Preston queried himself.';
  }
  document.getElementById('spMeta').textContent = meta;
  document.getElementById('tblPreston').innerHTML = rowsHtml;
  document.getElementById('spNote').innerHTML = note;
  document.querySelectorAll('#tblP124 tbody tr').forEach(tr => tr.classList.toggle('sel', Number(tr.dataset.n) === p124Sel));

  const svg = document.getElementById('svgPreston');
  svg.setAttribute('aria-label', 'Scatter chart of first-flowering date against temperature, 1865 to 1873. ' + title + '. ' + meta);
  const W = 640, H = 370, pad = { l: 66, r: 26, t: 34, b: 46 };
  const pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
  const xs = pts.map(p => p.x), ys = pts.map(p => p.doy);
  const minX = Math.floor(Math.min(...xs) - 0.5), maxX = Math.ceil(Math.max(...xs) + 0.5);
  const minY = Math.floor(Math.min(...ys) - 6), maxY = Math.ceil(Math.max(...ys) + 6);
  const xS = v => pad.l + ((v - minX) / Math.max(0.5, maxX - minX)) * pw;
  const yS = v => pad.t + (1 - (v - minY) / Math.max(5, maxY - minY)) * ph;
  const fit = ols(pts.map(p => [p.x, p.doy]));
  let h = `<text x="${pad.l}" y="20" font-size="13" font-weight="700" fill="#1b4965">${escH(title.length > 60 ? title.slice(0, 58) + '\u2026' : title)}</text>`;
  for (let i = 0; i <= 4; i++) {
    const v = minY + (maxY - minY) * i / 4, yy = yS(v);
    h += `<line x1="${pad.l}" x2="${W - pad.r}" y1="${yy}" y2="${yy}" stroke="#e6e2da" stroke-dasharray="3,3"/>`;
    h += `<text x="${pad.l - 8}" y="${yy + 4}" text-anchor="end" font-size="11" fill="#5a6577">${doyToLabel(v)}</text>`;
  }
  for (let xv = Math.ceil(minX); xv <= maxX; xv += 1) {
    const xx = xS(xv);
    h += `<line x1="${xx}" x2="${xx}" y1="${pad.t}" y2="${H - pad.b}" stroke="#efece6"/>`;
    h += `<text x="${xx}" y="${H - 24}" text-anchor="middle" font-size="11" fill="#5a6577">${xv}\u00b0C</text>`;
  }
  h += `<text x="${pad.l + pw / 2}" y="${H - 6}" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1b2430">College mean temperature, ${escH(win)} (\u00b0C)</text>`;
  if (fit) h += `<line x1="${xS(minX)}" y1="${yS(fit.b + fit.m * minX)}" x2="${xS(maxX)}" y2="${yS(fit.b + fit.m * maxX)}" stroke="#1b4965" stroke-width="2.2"/>`;
  for (const p of pts) {
    const cx = xS(p.x), cy = yS(p.doy);
    const col = p.x < (minX + maxX) / 2 ? '#1e6091' : '#ca6702';
    h += `<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="6" fill="${col}" stroke="#fff" stroke-width="1.3"/>`;
    h += `<text x="${(cx + 8).toFixed(1)}" y="${(cy + 4).toFixed(1)}" font-size="11" font-weight="700" fill="#1b2430">${p.y}</text>`;
  }
  svg.innerHTML = h;
}

// =========================================================================
// TAB 4: CSV DOWNLOADS
// =========================================================================
function downloadCSV(which) {
  let rows = [], name = '';
  if (which === 'master') {
    name = 'marlborough_master_1865___LAST___annual.csv';
    rows = [['year','temp_as_measured_c','temp_hom_direct_c','temp_source','rain_college_equiv_mm','rain_source','hadcet_c','hadseep_mm','notes']];
    for (const d of DATA.master) rows.push([d.y, d.tp??'', d.td??'', d.ts, d.r??'', d.rs, d.hc??'', d.hs??'', d.n]);
  } else if (which === 'wanham') {
    name = 'wanham_monthly_anomalies_1954_1978.csv';
    rows = [['year','month_num','month','score_T','score_R','score_S','author','gloss']];
    for (const d of DATA.wanham) rows.push([d.y, d.m, d.mn, d.t??'', d.r??'', d.s??'', d.au, d.g]);
  } else {
    name = 'preston_phenology_1865_1873.csv';
    rows = [['preston_num','common_name','latin_name','year','month','day','doy','mc_jf_c','mc_jfm_c','mc_fma_c','mc_mam_c']];
    for (const d of DATA.preston_rows) rows.push([d.num, d.sp, d.lat, d.y, d.m, d.d, d.doy, d.jf, d.jfm, d.fma, d.mam]);
  }
  const csv = rows.map(r => r.map(v => `"${String(v).replace(/"/g,'""')}"`).join(',')).join('\n');
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = name;
  a.click();
}

renderExplorer();
renderMaxMin();
renderMaxMinTables();
['chkMmCet', 'chkMmPre'].forEach(id => document.getElementById(id).addEventListener('change', renderMaxMin));
let mmNarrow = document.getElementById('svgMaxMin').parentElement.clientWidth < 700;
window.addEventListener('resize', () => { const n = document.getElementById('svgMaxMin').parentElement.clientWidth < 700; if (n !== mmNarrow) { mmNarrow = n; renderMaxMin(); } });
renderHeatmap();
initPreston();
renderPrestonMain();
renderSens();

const moreOpts = document.querySelector('details.chart-more');
if (moreOpts && window.innerWidth > 700) moreOpts.open = true;
document.querySelectorAll('nav.site-nav a[data-tab]').forEach(a => {
  a.addEventListener('click', () => showPanel(a.dataset.tab));
});
const toTop = document.getElementById('toTop');
if (toTop) {
  const syncTop = () => toTop.classList.toggle('show', window.scrollY > 600);
  window.addEventListener('scroll', syncTop, { passive: true });
  syncTop();
}
(function () {
  const box = document.getElementById('lightbox');
  if (!box) return;
  const pic = box.querySelector('img');
  function openLb(img) {
    pic.src = img.currentSrc || img.src;
    pic.alt = img.alt || '';
    box.hidden = false;
    box.classList.add('open');
    document.body.style.overflow = 'hidden';
  }
  function closeLb() {
    box.classList.remove('open');
    box.hidden = true;
    pic.removeAttribute('src');
    document.body.style.overflow = '';
  }
  document.querySelectorAll('img.zoomable').forEach(img => {
    img.tabIndex = 0;
    img.setAttribute('role', 'button');
    img.addEventListener('click', () => openLb(img));
    img.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openLb(img); } });
  });
  box.addEventListener('click', closeLb);
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeLb(); });
})();
const copyCite = document.getElementById('copyCite');
if (copyCite) {
  copyCite.addEventListener('click', async () => {
    const cite = 'Daw, T. (2026). A Wiltshire Weather Archive: Marlborough, 1865–2025. https://timdaw37.github.io/marlborough-weather/';
    try {
      await navigator.clipboard.writeText(cite);
      copyCite.textContent = 'Citation copied';
      setTimeout(() => { copyCite.textContent = 'Copy citation'; }, 1800);
    } catch (err) {
      window.prompt('Copy this citation', cite);
    }
  });
}
</script>
</body>
</html>
"""

def _f(v, d=2, unit=''):
    return ('+' if v >= 0 else '\u2212') + f"{abs(v):.{d}f}" + unit
nyrs = LAST - 1865 + 1
nt = nyrs - len(TRENDS['temperature_gap_years']); nr = nyrs - len(TRENDS['rain_gap_years'])
t_all = TRENDS['trends']['temperature_c_per_decade'][f'1865-{LAST}']
t_61 = TRENDS['trends']['temperature_c_per_decade'][f'1961-{LAST}']
c_all = TRENDS['trends']['hadcet_c_per_decade'][f'1865-{LAST}']
r_all = TRENDS['trends']['rain_mm_per_decade'][f'1865-{LAST}']
kpis = [
    ('Temperature years', f'{nt} / {nyrs}', f'1865\u2013{LAST} \u00b7 gaps left unfilled'),
    ('Rainfall years', f'{nr} / {nyrs}', f'1865\u2013{LAST}'),
    (f'Warming 1865\u2013{LAST}', _f(t_all['per_decade'], 2, ' \u00b0C/decade'), f"95% range {t_all['ci95_low']:+.2f} to {t_all['ci95_high']:+.2f} \u00b7 CET {_f(c_all['per_decade'],2)}"),
    (f'Warming 1961\u2013{LAST}', _f(t_61['per_decade'], 2, ' \u00b0C/decade'), f"95% range {t_61['ci95_low']:+.2f} to {t_61['ci95_high']:+.2f}"),
    (f'Rainfall 1865\u2013{LAST}', _f(r_all['per_decade'], 1, ' mm/decade'), f"95% range {r_all['ci95_low']:+.0f} to {r_all['ci95_high']:+.0f} mm"),
    ('Preston Phenology (1865\u201373)', '\u22127.07 d / +1\u00b0C', '10-species spring index (r = \u22120.834)'),
]
KPI_HTML = '\n'.join(f'  <div class="kpi"><div class="lbl">{a}</div><div class="val">{b}</div><div class="sub">{c}</div></div>' for a, b, c in kpis)
html_final = (HTML.replace('__WAN_TABLE__', WAN_TABLE).replace('__CONTENTS_HTML__', CONTENTS_HTML).replace('__KPI_HTML__', KPI_HTML).replace('__GH__', GH).replace('__NFILES__', str(N_FILES)).replace('__NMB__', f'{N_BYTES/1048576:.1f}').replace('__VOLLO__', str(VOLS[0])).replace('__VOLHI__', str(VOLS[-1])).replace('__LAST__', str(LAST)).replace('__LASTM1__', str(LAST - 1))
              .replace('__MM_PARA__', MM_PARA).replace('__PRESTON_H2__', PRESTON_H2).replace('__PRESTON_PARA__', PRESTON_PARA).replace('__P124_H2__', P124_H2).replace('__P124_PARA__', P124_PARA).replace('__P124_CAVEAT__', P124_CAVEAT).replace('__NR__', str(nr)).replace('__NYRS__', str(nyrs))
              .replace('__PAYLOAD_JSON__', json.dumps(payload, separators=(',', ':'))))
out_html = os.path.join(WEB_DIR, 'marlborough_160yr_climate_explorer.html')
# The live site serves docs/, so href="data/..." works there. The web/ copy is
# opened from the repository, so point its download links at ../docs/data/.
web_html = html_final.replace('href="data/preston_phenology_124', 'href="../docs/data/preston_phenology_124').replace('href="data/marlborough_master_1865_2025_annual.csv"', 'href="../docs/data/marlborough_master_1865_2025_annual.csv"')
with open(out_html, 'w', encoding='utf-8') as f:
    f.write(web_html)
docs_html = os.path.join(BASE, 'docs', 'index.html')
os.makedirs(os.path.dirname(docs_html), exist_ok=True)
html_final = html_final.replace('__SITE_META__', site_meta('A Wiltshire Weather Archive', INDEX_DESC, ''))
html_final = tidy_text(add_blank_targets(html_final))
with open(docs_html, 'w', encoding='utf-8') as f:
    f.write(html_final)
explorer_docs = os.path.join(BASE, 'docs', 'marlborough_160yr_climate_explorer.html')
explorer_meta = site_meta(
    'A Wiltshire Weather Archive',
    INDEX_DESC,
    'marlborough_160yr_climate_explorer.html',
    canonical='https://timdaw37.github.io/marlborough-weather/',
)
explorer_html = tidy_text(add_blank_targets(html_final.replace(
    site_meta('A Wiltshire Weather Archive', INDEX_DESC, ''),
    explorer_meta,
)))
with open(explorer_docs, 'w', encoding='utf-8') as f:
    f.write(explorer_html)
print(f"Built self-contained interactive explorer: {out_html} & {docs_html} ({os.path.getsize(out_html):,} bytes)")
print(f"  also {explorer_docs}")
