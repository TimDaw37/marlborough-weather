# Changelog

Changes to the archive, newest first.

## Companion phenology site linked from the weather archive (28 December 2026)

### Added

- **Companion site links** to [Marlborough Phenology Explorer & Spring 2027 Forecaster](https://timdaw37.github.io/marlborough-phenology/) ([repository](https://github.com/TimDaw37/marlborough-phenology)): a Flowering-section callout on the main page, a Phenology item in the site navigation, and matching links in the README, methods, and modern-data audit.

### Unchanged

- The historical and modern CSV series.

## Site layout polish for desktop and phones (28 December 2026)

### Changed

- **Main page:** shorter hero, headline findings nearer the top, sticky section navigation, back-to-top, compact mobile chart controls, and a click-to-enlarge view of the Figure 11 chart.
- **Reading pages:** headers aligned with the centred text column, wrapping tables, a contents list on long pages, and the same chart lightbox.
- **Modern-data audit page:** the short answer comes first; commit hashes and file paths sit at the end.
- **Figure 11** is titled “1994–2025 HadUK-Grid Splice & Flowering-Date Audit”.
- **Phone charts:** the temperature and rainfall charts now fit a narrow screen, so 1940–2025 is visible without scrolling sideways.
- **File list:** the repository listing is collapsed by default, housekeeping files are omitted, and file links have larger tap targets.
- **Subpages:** tables wrap, the data-dictionary WANHM contents link is corrected, pages share a compact site nav, chart images load lazily, and link previews include canonical URLs and image size.

### Unchanged

- The historical and modern CSV series.

## Audit of the 1994–2025 HadUK-Grid splice, and the flowering-date check (28 December 2026)

### Added

- **Modern-data audit** ([MODERN_DATA_AUDIT.md](MODERN_DATA_AUDIT.md)): what the 1994–2025 values are (HadUK-Grid 1 km cell, not a College thermometer), how they differ from the College instruments, the small unhomogenised offset, splice tests against HadCET, the internal College steps in 1984 and 1990–93, and flowering-date checks (JNCC UK Spring Index, Fitter & Fitter 2002, Büntgen et al. 2022 with the species-mix caveat, and Marlborough hawthorn and horse-chestnut). Verified figures: `data/modern_data_audit.json`.
- **Chart** `charts/fig11_splice_and_phenology_audit.png`, drawn by `scripts/plot_fig11_splice_and_phenology_audit.py`: annual means across the 1993/94 splice, Tmax/Tmin/DTR against HadCET, and flowering-date implied versus observed spring warming.
- **README and the site** now say plainly that 1994–2025 is the 1 km grid cell, and they point to the 1984 and 1990–93 College steps.

### Unchanged

- The historical and modern CSV series. The audit is documentation and a chart; it does not rewrite the master files.

## Wording: tables for 124 species, one table each (2 December 2026)

The main page and the Preston tab now say that he published tables for 124 species, one table each, rather than "124 species tables". The note that he wrote that each table involved more than 150,000 figures and the 124 tables nearly twenty million (p. 96) is unchanged.

## Preston phenology on the main page, and a correction to what he published (2 December 2026, published as 1a3b802)

### Changed

- **The sentence that Preston "hand-calculated nearly twenty million figures across 123 species"** is replaced. Those twenty million figures are his own words on p. 96 of *MCNHS Report No. 18* (Christmas 1873), referring to the 124 tables, not to 123 species. The appendix runs to p. 166, not p. 160. The page now describes what he recorded: the first flowering date in each of the nine years 1865–1873, with the mean temperature, mean daily rainfall and number of rainy days in the six weeks before flowering, and nine-year averages of those figures (p. 96 and the tables from p. 105). We transcribed 14 species.
- **A short spring-flowering section** now sits in the main page flow, after the rainfall chart, with the 10-species spring index (about −7 days per +1 °C, r = −0.83, against the College January–March mean, 1865–73). The lead mentions it, and the detailed species explorer remains in the Preston tab.

## Days and nights: maximum and minimum temperature (2 December 2026, published as f59e496)

### Added

- **Mean annual maximum and minimum temperature, 1865–2025** (`data/marlborough_maxmin_annual_1865_2025.csv`, `data/marlborough_maxmin_summary.json`): the College series, the HadUK-Grid 1 km cell at the College for 1884–2025, and Met Office HadCET maximum and minimum from 1878 as a national check. New scripts `scripts/download_haduk_maxmin_early.py` (HadUK-Grid monthly maximum and minimum, 1884–1960) and `scripts/build_maxmin_series.py`; new data `data/haduk_grid_marlborough_1km_tasmax_tasmin_monthly_1884_2025.csv` and `data/reference/hadcet_maxtemp_monthly_totals.txt`, `hadcet_mintemp_monthly_totals.txt`; new chart `charts/fig10_marlborough_max_min.png`.
- **Page:** a "Days and nights" chart with the gap between day and night underneath, a legend for every line, a tick-box for central England and one that removes the 1984 site-move step, and a short plain-English summary. At the Marlborough grid cell nights warmed slightly more than days over the whole record, but days have warmed faster than nights since the 1960s, so the night-led pattern fits only the earlier record.
- **The 1984 site move** is handled as in the mean series: the College columns are as measured, and `*_pre1984_site` columns remove the post-1984 step (+0.112 °C maximum, +0.061 °C minimum against the grid cell).

### Fixed

- **Narrow screens:** text sub-pages no longer scroll sideways at 390 px (code blocks scroll inside the page, long file names and links wrap, images fit the width).

## Audit fixes (2 December 2026)

### Fixed

- **WANHM "figures mentioned" were mis-read in many years.** The numbers quoted in the reports had been taken with a simple pattern that read a year as inches (1963, 1971), lost decimal points and signs, split one value into fragments, and treated range hyphens as minus signs. They are now read by `scripts/wanham_figures.py` (decimal separators, years, ranges, sign, plausible bounds, and °C/°F and mm/inch pairs must agree), and `data/wanham_prose_extremes_1954_1978.csv` is regenerated with `scripts/refresh_wanham_figures.py`. Figures that cannot be read reliably are dropped.
- **Methods, report and bug-report pages** showed literal `**` where bold text contained code; the Markdown converter now handles emphasis around code and links.
- **Page:** the model-fit table scrolls inside its card on phones; the Trend view control stacks on narrow screens; the temperature chart legend names the HadCET line, the LOESS curve and the centred 30-year mean; the rainfall chart has hover tooltips; the WANHM heatmap keeps its Year column in view; every page has a description, a favicon and Open Graph tags and `lang="en-GB"`; the Preston chart has a text description; "R. A. U. Jennings" no longer breaks across lines.

## First public release (prepared 1 December 2026)

### Added

- **WANHM year-by-year summaries** ([articles/wanham_weather_1954_1978_summaries.md](articles/wanham_weather_1954_1978_summaries.md)): author, title, volume and pages, a link to the exact Internet Archive page scan, a summary in our own words, at most one short quotation and the year's figures, for each of the 25 reports (1954–1978). The verbatim transcription stays out of the repository.
- **Interactive page** rebuilt to name the archives first, then the WANHM reports as the key source not previously brought together, with summaries and scans linked at the top; the 160-year series, Preston, the MIDAS audit and the rural comparison follow; a grouped list links every public file.
- **Trend views** on the 160-year chart: straight line, smooth curve (LOESS and 30-year mean), step changes, hinge, and CO2 overlay with R², each also computed for HadCET. New script `scripts/build_trend_views.py`, results `data/marlborough_trend_views.json`, figure `charts/fig9_marlborough_trend_views.png`.
- **Annual CO2 reference** (`data/reference/co2_annual_1865_2025.csv`, `scripts/fetch_co2_reference.py`): Law Dome ice-core spline to 1958, NOAA GML Mauna Loa from 1959; adds 2025.
- **Documentation:** [METHODS.md](METHODS.md), [DATA_DICTIONARY.md](DATA_DICTIONARY.md) and this changelog.
- **Rebuild scripts:** `scripts/build_college_master_1865_1993.py` (rebuilds the College series from public inputs, with `--check`), `scripts/build_lyneham_reference.py`, and a cleaned `scripts/analyze_rural_neighbours.py`.
- **MIDAS Open station metadata** (`data/reference_midas_meta/`, OGL v3) so the choice of rural neighbours can be checked.
- HadUK-Grid extension to 2025 and the six-station rural audit are part of this release (see the report).

### Changed

- **Rainfall Rescue is used wherever it differs from the Monthly Weather Report** (1886–1920), with the reason stated in the README and METHODS.
- **WANHM public data are numeric only.** `data/wanham_weather_1954_1978.json` no longer carries narrative text, and `data/wanham_prose_extremes_1954_1978.csv` holds numbers and short labels rather than report fragments.
- **Page links corrected** for the 1963 and 1965 reports (they now open the first page of each report on the Internet Archive).
- The page's **HadCET comparison line** is shifted by −0.46 °C, the mean Marlborough-minus-CET difference at the same years (it was a fixed −0.51 °C).
- `scripts/build_datasets.py`, `scripts/validate_datasets.py` and `scripts/build_interactive_web_explorer.py` updated to match.

### Deliberately not included

- Data and scripts for a neighbouring private weather station. Only the acknowledgement sentence is kept; the station was used as an independent check and its data are not republished.
- The verbatim WANHM transcription (copyright). The scans are the authority.
- Raw MIDAS daily files and other people's station data; the downloaders fetch what is redistributable.
- Superseded charts and earlier trend experiments, which the trend views above replace.

### Known limits

- The College builder reproduces the published College series except for the annual temperature in 1950, 1957 and 1976, where it differs by up to 0.02 °C (cause unresolved).
- Transcriptions from scans cannot be regenerated by script; raw MIDAS daily files must be fetched with the downloaders (free CEDA account).
- The raw College series has a maximum-temperature step near 1990 that is flagged, not adjusted.
