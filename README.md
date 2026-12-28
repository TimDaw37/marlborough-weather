# A Wiltshire Weather Archive

**Marlborough, 1865–2025**

Compiled by **Tim Daw, Sarsen.org**. Repository: [github.com/TimDaw37/marlborough-weather](https://github.com/TimDaw37/marlborough-weather).

This repository brings together the Marlborough weather record from 1865 to 2025, drawn from several archives:

- **Marlborough College observations**, held as Met Office MIDAS Open at CEDA (station 00891)
- The Met Office *Monthly Weather Report*
- The Met Office Ten Year Rainfall Sheets, via *Rainfall Rescue* (Hawkins et al. 2022)
- Met Office HadUK-Grid (from 1994, adjusted to the College)
- Neighbouring rural Met Office stations, and RAF Lyneham
- Central England Temperature (HadCET)
- The *Report of the Marlborough College Natural History Society* (1865–1883), from Internet Archive scans

The key source, and the one not previously brought together, is the set of 25 annual weather reports printed in the *Wiltshire Archaeological and Natural History Magazine* (WANHM) for 1954–1978, written for the Wiltshire Archaeological and Natural History Society (WANHS) by **R. A. U. Jennings** (1954–1965) and **T. E. Rogers** (1966–1978). They were read from the Internet Archive page scans. Most of the earlier record was also read by eye from scanned pages and checked against Met Office records.

## The WANHM weather reports, 1954–1978

Each report sets the year against the average and describes it month by month, including such events as the freeze of early 1963 and the drought of 1976.

- **Start here:** [year-by-year summaries of all 25 reports](articles/wanham_weather_1954_1978_summaries.md): volume and pages, a link to the exact page scan on the Internet Archive, a short summary in our own words, and the year's figures. The scans are the authority.
- **The monthly record:** all 300 months as symbols and scores in [data/wanham_monthly_anomalies_1954_1978.csv](data/wanham_monthly_anomalies_1954_1978.csv), shown as a heatmap in the [interactive page](docs/index.html); printed annual totals in [data/wanham_annual_totals_1966_1978.csv](data/wanham_annual_totals_1966_1978.csv).
- The full report texts are copyright and are not republished here.

**Where to look**

- **Interactive page:** [docs/index.html](docs/index.html) (open locally in a browser) or the GitHub Pages copy at [timdaw37.github.io/marlborough-weather](https://timdaw37.github.io/marlborough-weather/). It names the archives first, then the WANHM reports as the key source not previously brought together, offers five trend views of the 160-year series, and links every file below.
- **Research report:** [WANHM_Weather_Records_Report.md](WANHM_Weather_Records_Report.md)
- **Methods, data dictionary and change log:** [METHODS.md](METHODS.md), [DATA_DICTIONARY.md](DATA_DICTIONARY.md), [CHANGELOG.md](CHANGELOG.md)
- **Audit of the 1994–2025 HadUK-Grid splice, and the flowering-date check:** [MODERN_DATA_AUDIT.md](MODERN_DATA_AUDIT.md)
- **Companion site / related archive:** [Marlborough Phenology Explorer & Spring 2027 Forecaster](https://timdaw37.github.io/marlborough-phenology/) ([github.com/TimDaw37/marlborough-phenology](https://github.com/TimDaw37/marlborough-phenology)). Scan-verified 1865–1908 flowering dates, a 2015–2026 Wiltshire iNaturalist comparison, the 162-year Marlborough Spring Index, and a live Spring 2027 flowering forecast.
- **Sample checks of the data against their sources:** [VERIFY_SAMPLES.md](VERIFY_SAMPLES.md)
- **MIDAS data problems reported to CEDA / Met Office:** [CEDA_MIDAS_00891_Marlborough_Bug_Report.md](CEDA_MIDAS_00891_Marlborough_Bug_Report.md)
- **Marlborough College Natural History Society survey (1865–1883):** [marlborough_college_nhs_survey.md](marlborough_college_nhs_survey.md)
- **Licence and citation:** [LICENSE](LICENSE), [CITATION.cff](CITATION.cff)

![Marlborough annual temperature and rainfall, 1865–2025. College observations to 1993; Met Office HadUK-Grid 1 km cell from 1994.](charts/fig5_marlborough_1865_2025.png)

## How the series is built

| Years | Source |
| :--- | :--- |
| 1865–1883 | *Report of the Marlborough College Natural History Society* tables, transcribed from Internet Archive scans |
| 1884–1885 (and 1905–1920 temperature) | Met Office *Monthly Weather Report* |
| 1886–1960 (rainfall) | Met Office Ten-Year Sheets via *Rainfall Rescue* (Hawkins et al. 2022) |
| 1875–1993 | Met Office MIDAS Open, station 00891 Marlborough College (three archive errors corrected, see the bug report) |
| 1967, 1968, 1978 (rainfall) | Figures printed in WANHM where MIDAS is incomplete |
| 1994–2025 | **Met Office HadUK-Grid, adjusted to Marlborough College**: the 1 km grid cell containing the College site, not a College thermometer |

Where Rainfall Rescue and the Monthly Weather Report differ, we use Rainfall Rescue: it transcribes the Met Office Ten Year Rainfall Sheets, compiled after the Monthly Weather Report and incorporating later corrections, and each value was keyed independently by several volunteers (Hawkins et al. 2022, Geoscience Data Journal, https://doi.org/10.1002/gdj3.107). MWR totals for 1909, 1919 and 1920 differ by up to 0.5 in.

Years without a complete record (for example 1886–1904 temperature, 1962–1964 and 1989) are left empty rather than filled.

**Joining HadUK-Grid to the College record.** Over 1961–1993, 384 months where both exist, the College and its HadUK-Grid cell agree very closely: monthly correlation 0.999 for maximum temperature and 0.996 for minimum; the College averages 0.03 °C warmer in maximum and 0.01 °C cooler in minimum temperature, and receives 1.005 times the grid's rainfall (24 complete years). These small offsets are applied from 1994. Applying them to 1961–1993 reproduces the College's annual mean to within 0.08 °C on average and annual rainfall to within 2 mm. One caution: HadUK-Grid was built partly from the College's own observations until the station closed, so the agreement is expected and is not a fully independent test; after 1993 the grid relies on surrounding stations. The College ran slightly warmer against the grid in 1984–1993 than in 1961–1983 (about 0.1 °C in maximum temperature), consistent with the known site change; using the earlier offsets instead would lower 1994–2025 by about 0.03 °C. Details: [data/haduk_college_overlap_stats.json](data/haduk_college_overlap_stats.json).

**Audit of the modern data (28 December 2026).** From 1994 the series is the HadUK-Grid 1 km cell, not a College thermometer. The College station has no complete year after 1993. The modern values are quality-controlled and gridded, not homogenised; the only adjustment is the small offset above, about +0.013 °C on the annual mean. Against HadCET the 1993/94 join is clean: Marlborough minus CET changes by −0.04 °C over 10 complete years either side (p = 0.45) and −0.02 °C over 15 years (p = 0.63). The known non-climatic steps sit inside the College record: about +0.15 to +0.20 °C from 1984, and a Tmax jump of about +0.3 °C in 1990–93, which is flagged and not adjusted. Flowering dates independently confirm spring warming of the order of 1–2 °C. The JNCC UK Spring Index (11.4 days earlier, 1998–2025 against 1891–1947) implies 1.3–2.5 °C; the Marlborough series shows +1.36 °C for March–April. Marlborough hawthorn and horse-chestnut (2016–2026 against 1865–1908) are 14–17 days earlier, implying 1.4–1.7 °C. Büntgen et al. (2022)'s 26-day headline is inflated by a change in which species were recorded. Full note: [MODERN_DATA_AUDIT.md](MODERN_DATA_AUDIT.md).

![Audit of the 1994 splice against HadCET, and flowering dates as an independent check](charts/fig11_splice_and_phenology_audit.png)

## Main findings

1. **Marlborough has warmed, and faster recently.** Straight-line trends in annual mean temperature (95% range in brackets, allowing for year-to-year persistence):
   - 1865–2025: **+0.10 °C per decade** (+0.07 to +0.12), about 1.5 °C over the whole period. Central England Temperature: +0.09.
   - 1921–2025: **+0.14 °C per decade** (+0.09 to +0.19). Central England: +0.12.
   - 1961–2025: **+0.31 °C per decade** (+0.23 to +0.38). Central England: +0.27.
   - **The shape is less certain than the rate.** The explorer and [fig9](charts/fig9_marlborough_trend_views.png) show the same 138 annual means five ways. A step model finds breakpoints at 1920, 1990 and 2011 (segment means 8.72, 9.03, 9.82 and 10.35 °C); a hinge bends at 1985 (+0.04 °C per decade before, +0.38 after); a smooth curve rises slowly to the 1970s and faster after; and temperature against ln(CO2) gives R² = 0.52 (Central England, same years: 0.43). They fit about equally well, so the shape alone cannot say what caused the change, and the College record has a maximum-temperature step near 1990 that Central England does not show. Details and limits: [METHODS.md](METHODS.md) section 10.
2. **30-year averages tell the same story.** Marlborough's mean temperature was 8.75 °C in 1865–1885, 9.07 °C in 1921–1950, 9.00 °C in 1961–1990 and 9.93 °C in 1991–2020. The mid-century decades were flat; almost all the warming since Victorian times has come after the 1980s. The warmest years on record are 2022 and 2025 (both 10.91 °C), then 2023 (10.84 °C).
3. **No long-term trend in rainfall.** Annual rainfall trends are small and indistinguishable from zero over all three periods (1865–2025: −0.7 mm per decade, range −5.6 to +4.3). 30-year averages: 770 mm (1881–1910), 848 mm (1921–1950), 784 mm (1961–1990), 823 mm (1991–2020). The 1966–1978 WANHM years were a dry spell; recent wet years such as 2023 (1,108 mm) sit alongside 1903 (1,130 mm), 1927 (1,126 mm), 1882 (1,112 mm) and 1960 (1,110 mm).
4. **The WANHM reports are a reliable record.** All 300 monthly symbols (`---` to `+++`), once two editorial quirks are corrected (1954–55 rainfall signs reversed; columns swapped in 1959 and 1962–65), match the College's own MIDAS observations closely: Spearman ρ = 0.90 for temperature and 0.90 for rainfall.
5. **Victorian flowering dates confirm the early record.** Rev. T. A. Preston's 1865–1873 tables show spring flowers opening about 7 days earlier for each 1 °C warmer spring (10-species index, r = −0.83). The longer 1865–1908 series, modern Wiltshire comparison and Spring 2027 forecast are on the [companion phenology site](https://timdaw37.github.io/marlborough-phenology/).
6. **No town-warming effect at the College (1921–1993).** Against six rural MIDAS stations within 40 km, Marlborough's night-time minima show no drift (+0.002 °C per decade); the College sits in a cold-air pocket in the Kennet valley.
7. **Three errors found in MIDAS Open.** Rainfall for all of 1960 and August 1932 was stored without the inch-to-millimetre conversion, and June 1951 was filled with zeros.

![How fast Marlborough has warmed, from three starting points](charts/fig8_marlborough_warming_rates.png)

![Victorian phenology, 1865–1873](charts/fig6_preston_phenology_1865_1873.png)

![Six-station rural comparison, 1921–1996](charts/fig7_rural_uhi_homogenization_1921_1996.png)

**Method in brief.** Trends are ordinary least-squares straight lines through the annual values, using only years with a complete record. The 95% range is widened for year-to-year persistence (lag-1 autocorrelation of the residuals). Temperatures are as measured at the College (MIDAS) to 1993, then the HadUK-Grid 1 km cell adjusted to that level from 1994. The College record has a site step from 1984 and a maximum-temperature step in 1990–93. Using the alternative site-adjusted College series instead changes the trends by less than 0.01 °C per decade. Results: [data/marlborough_trends_summary.json](data/marlborough_trends_summary.json). The alternative trend views (smooth curve, step changes, hinge, CO2) are described in [METHODS.md](METHODS.md).

## Key files

Everything public is listed, with a one-line description of each file, in the grouped contents at the foot of the [interactive page](docs/index.html). The main ones:

| Path | Contents |
| :--- | :--- |
| `articles/wanham_weather_1954_1978_summaries.md` | Year-by-year summaries of the 25 WANHM reports, with page-scan links |
| `data/wanham_*.csv`, `data/wanham_weather_1954_1978.json` | WANHM monthly symbols, printed totals and numbers from the reports (no report text) |
| `data/marlborough_master_1865_2025_annual.csv` | Annual master series, 1865–2025, with the source of each year |
| `data/marlborough_college_1865_1993_annual.csv` | The College-only part of the series |
| `data/haduk_grid_marlborough_1km_monthly_1961_2025.csv`, `data/haduk_college_overlap_stats.json` | HadUK-Grid at the College cell, and the overlap statistics and offsets applied |
| `data/marlborough_trends_summary.json`, `data/marlborough_trend_views.json` | Straight-line trends and 30-year averages; the five trend views with breakpoints and CO2 R² |
| `data/marlborough_college_1865_1883_*`, `data/preston_phenology_*` | Victorian MCNHS tables and Preston's first-flowering dates |
| `data/mwr_marlborough_*.csv`, `data/midas_*.csv`, `data/midas_*.json` | Met Office *Monthly Weather Report* values; MIDAS-derived tables; rural-neighbour audit |
| `data/reference/` | HadCET, HadUKP, RAF Lyneham, annual CO2 and the Rainfall Rescue sheets |
| `data/reference_midas_meta/` | MIDAS Open station metadata (OGL v3) |
| `MODERN_DATA_AUDIT.md`, `data/modern_data_audit.json` | Audit of the 1994–2025 HadUK-Grid splice and the flowering-date check |
| `charts/` | Figures 1, 2 and 5 to 11 |
| `scripts/` | Python scripts to download, build, check and chart everything |
| `METHODS.md`, `DATA_DICTIONARY.md`, `CHANGELOG.md` | How it was made, every column, what changed |

## Reproducing

```bash
pip install -r requirements.txt
python scripts/validate_datasets.py                   # consistency checks on the data files
python scripts/build_college_master_1865_1993.py --check   # rebuild the College series and compare
python scripts/build_modern_extension_and_trends.py   # master series, trends, fig5, fig8
python scripts/build_trend_views.py                   # trend views, fig9
python scripts/plot_fig11_splice_and_phenology_audit.py  # splice and phenology audit chart
python scripts/build_interactive_web_explorer.py      # docs/index.html
python scripts/make_verify_samples.py                 # random sample checks
```

Raw MIDAS daily files (`data/midas_*/`) and HadUK-Grid downloads are not included. To fetch them, register for a free CEDA account (https://accounts.ceda.ac.uk/), set `CEDA_API_TOKEN` in your environment and run `scripts/download_midas_marlborough.py`, `scripts/download_midas_station_polite.py` and `scripts/download_haduk_grid_point_polite.py` (then `scripts/combine_haduk_point_csvs.py`). `scripts/fetch_reference_hadobs.py`, `scripts/build_lyneham_reference.py` and `scripts/fetch_co2_reference.py` fetch HadCET and HadUKP, NOAA GHCN-Daily (RAF Lyneham) and annual CO2 without a token. The downloaders make one request at a time and pause between requests. The full order, and what cannot be rebuilt (transcriptions read from scans, and the WANHM dataset builder, whose inputs are held locally), are in [METHODS.md](METHODS.md) sections 12 and 13. The College builder matches the published series except for three annual temperatures (1950, 1957, 1976) that differ by up to 0.02 °C.

## Sources, licences and thanks

- **Code** (`scripts/`, `docs/index.html`): [MIT License](LICENSE).
- **Transcriptions, derived data, text and figures**: CC-BY 4.0.
- **Met Office data** (MIDAS Open station 00891 and six rural neighbours, `dataset-version-202607`; *Monthly Weather Reports*; HadCET; HadUKP; HadUK-Grid) contain public sector information licensed under the [Open Government Licence v3.0](http://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
- **HadUK-Grid**: Met Office; Hollis, D.; Carlisle, E.; Kendon, M.; Packman, S.; Doherty, A. (2026): *HadUK-Grid Gridded Climate Observations on a 1km grid over the UK, v1.3.2.ceda (1836–2025)*. NERC EDS Centre for Environmental Data Analysis. doi:10.5285/789b3065d74a4c948ab05d33556c86d0. Method: Hollis, D., McCarthy, M., Kendon, M., Legg, T. and Simpson, I. (2019), HadUK-Grid – A new UK dataset of gridded climate observations, *Geoscience Data Journal*, 6, 151–159.
- **Rainfall Rescue**: Hawkins, E. et al. (2022), *Geoscience Data Journal*, 10(2), 246–261; data CC-BY 4.0, https://github.com/ed-hawkins/rainfall-rescue.
- **RAF Lyneham**: NOAA NCEI GHCN-Daily station UKE00102158 (public domain).
- **Atmospheric CO2**: NOAA Global Monitoring Laboratory, Mauna Loa annual mean (1959 on); Law Dome ice-core spline, MacFarling Meure, C. et al. (2006), *Geophysical Research Letters* 33, L14810, via NOAA NCEI Paleoclimatology (1865–1958). NOAA public data, cited.
- **MIDAS Open station metadata** (`data/reference_midas_meta/`): Met Office, OGL v3.
- **WANHM (1954–1978) and MCNHS Reports (1865–1883)**: scans via the Biodiversity Heritage Library and Internet Archive; pre-1929 MCNHS volumes are public domain. WANHM is the work of the Wiltshire Archaeological and Natural History Society and its authors: we publish only our own summaries, numbers and short labels, with at most one short quotation per year and a link to the scan of each report.
- **Independent check**: The 1984–1996 overlap between Marlborough College (MIDAS 00891) and Eric Gilbert's Windrush Weather station agrees closely (monthly temperature r ≈ 0.997, rainfall r ≈ 0.975) and was used only as an independent check. Thanks to Eric Gilbert, https://www.windrushweather.co.uk/.
- **Flowering-date check**: JNCC UK Spring Index; Fitter, A. H. and Fitter, R. S. R. (2002); Büntgen, U. et al. (2022); Marlborough hawthorn and horse-chestnut from the related phenology archive, historical 1865–1908 and iNaturalist 2016–2026. Details: [MODERN_DATA_AUDIT.md](MODERN_DATA_AUDIT.md).
