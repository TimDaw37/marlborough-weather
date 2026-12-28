# Data dictionary

Every data file in the repository, with its source, licence and columns. Years are calendar years; temperatures are °C unless a column name says `_f` (°F); rainfall is mm unless `_in` (inches). Empty cells mean "not available", never zero. How the files are made: [METHODS.md](METHODS.md). Licences: code MIT, our transcriptions and derived data CC BY 4.0, Met Office data OGL v3, Rainfall Rescue CC BY 4.0, NOAA data public (cite NOAA). See [LICENSE](LICENSE).

Contents: [WANHM](#wanhm-weather-reports-1954-1978) · [Marlborough series and trends](#the-marlborough-series-and-trends) · [Victorian records and Preston](#victorian-records-and-preston) · [MIDAS, MWR and rural neighbours](#midas-monthly-weather-reports-and-rural-neighbours) · [Reference data](#reference-data) · [Charts](#charts-and-documents) · [Modern-data audit](#modern-data-audit)

## WANHM weather reports, 1954–1978

Source: *Wiltshire Archaeological and Natural History Magazine*, Vols. 56–74, transcribed from the Internet Archive page scans. Numbers and short labels only; the report text is not published.

### `data/wanham_monthly_anomalies_1954_1978.csv` (300 rows: 25 years × 12 months)

| Column | Meaning |
| :--- | :--- |
| `year`, `month_num`, `month` | Year, month number and abbreviated name |
| `volume`, `pages`, `author` | WANHM volume, page(s) of the report, author (R. A. U. Jennings 1954–65; T. E. Rogers 1966–78) |
| `raw_column_order` | Order of the columns in the printed grid: `TRS` or `RTS` (1959 and 1962–65) |
| `raw_sign_convention` | `excess_deficiency` (`+` = more) or `better_worse` (the 1954–55 rainfall column, where `+` meant better, that is drier) |
| `raw_T`, `raw_R`, `raw_S` | Symbols as printed for temperature, rainfall, sunshine (`---` to `+++`, `O` for average) |
| `std_T`, `std_R`, `std_S` | The same after fixing column order and signs, so `+` always means warmer, wetter, sunnier |
| `score_T`, `score_R`, `score_S` | Integer score from −3 (`---`) to +3 (`+++`); 0 is average |
| `remark` | The short label printed beside the month, where there is one |
| `data_note` | Flags for original print errors and other points about the row |

### `data/wanham_annual_totals_1966_1978.csv` (13 rows)

Annual totals and long-term averages as printed for Marlborough College, with comparisons. `year`, `volume`, `pages`, `author`, `station`; `printed_temp_c`/`printed_temp_f`, `printed_rain_mm`/`printed_rain_in` (whichever units were printed); `temp_c_std`, `rain_mm_std` (converted); `sun_hrs`; `avg_temp_c_std`, `avg_rain_mm_std`, `avg_sun_hrs` (printed long-term averages); `temp_anom_c`, `rain_anom_mm`, `rain_pct_of_avg`, `sun_anom_hrs`, `sun_pct_of_avg` (year minus average, or per cent of it); `ia_identifier`, `ia_url` (the Internet Archive item and the page where the report begins).

### `data/wanham_monthly_numeric_1976_1978.csv` (39 rows)

The full monthly tables printed in 1976–1978 (and the whole-year row). `year`, `period` (month or `Year`), `month_num`; temperature: `av_max_c`, `av_min_c`, `mean_c`, `air_frost_days`, `abs_max_c`, `abs_min_c`, `lt_mean_temp_c`, `lt_temp_years` (long-term mean and number of years); rain: `rain_days`, `rainfall_mm`, `lt_mean_rain_mm`, `lt_rain_years`; sunshine: `sun_hrs`, `sun_estimated` (True where estimated), `sunless_days`, `lt_mean_sun_hrs`, `lt_sun_years`; `print_note` flags printing points.

### `data/wanham_marlborough_deviations_1968_1977.csv` (10 rows) and `data/wanham_marlborough_rainfall_1969_1976.csv` (8 rows)

Multi-year summaries embedded in the 1976 and 1977 reports. Deviations: `year`, `temp_dev_c`, `rain_dev_mm`, `sun_dev_hrs` from the printed baseline (`baseline_temp_c`, `baseline_rain_mm`, `baseline_sun_hrs`), `source_report_year`, `source_volume`. Rainfall: `year`, `rainfall_mm`, `source_report_year`, `source_volume`.

### `data/wanham_prose_extremes_1954_1978.csv` (25 rows)

Counts and numbers noted in each report, not the text: `year`, `volume`, `pages`, `author`, `narrative_words` (length of the report), `temp_mentions`, `rain_mentions`, `sun_mentions` (the numbers and units mentioned, read by `scripts/wanham_figures.py`: years, range hyphens, snow depths and implausible values are left out, and a figure that cannot be read reliably is dropped rather than guessed), `frost_snow_mention_count`, `rainday_sunless_mention_count`, `record_comparisons` (labels for comparisons with records), `ia_url`.

### `data/wanham_weather_1954_1978.json`

The numeric tables as structured JSON: `source`, `years_covered`, `station`, `reports` (per-year volume, pages, author, scan link and figures), `embedded_tables`, and a `narrative_note` saying that the narrative text is deliberately not included.

### `data/validation_analysis_results.json`

Statistics from checking the WANHM symbols against measured values: `test1_internal_calibration_1976_1978` (symbols vs the printed monthly numbers), `test2_annual_symbolic_vs_instrumental_1966_1978`, `test3_external_validation_wanham` (300 months against MIDAS), `test4_homogenization`, `test5_trends`.

## The Marlborough series and trends

### `data/marlborough_master_1865_2025_annual.csv` (161 rows)

The assembled annual series.

| Column | Meaning |
| :--- | :--- |
| `year` | Calendar year |
| `temp_source` | Where the temperature came from (Marlborough College NHS adopted mean; Met Office MWR; MIDAS 00891; or "Met Office HadUK-Grid, adjusted to Marlborough College" from 1994). From 1994 this is the HadUK-Grid 1 km cell, not a College thermometer. Empty if there is no value |
| `mean_temp_c_raw` | Annual mean temperature, (Tmax + Tmin) / 2 as measured at the College, or HadUK-Grid adjusted to the College level from 1994. The series used for trends. The College record has a site step from 1984 and a maximum-temperature step in 1990–93 |
| `mean_temp_c_hom_college_1984` | The same series on the College's post-1984 level (identical to `mean_temp_c_raw`) |
| `mean_temp_c_hom_college_pre1984` | Alternative on the pre-1984 level: 0.145 °C less for 1984–1993, and 0.044 °C less from 1994 |
| `rain_source` | Where the rainfall came from (including the bug-corrected, WANHM-printed and bridged cases) |
| `rain_mm_raw` | Annual rainfall from the source |
| `rain_mm_college_equiv` | College-equivalent rainfall (the HadUK-Grid years are multiplied by 1.0051). Used for trends |
| `hadcet_c`, `hadseep_mm` | Met Office HadCET annual mean and HadSEEP (south-east England) annual rainfall, for context |
| `lyneham_c`, `lyneham_rain_mm` | RAF Lyneham annual values where complete, for context |
| `notes` | Per-year notes (gaps, bridged months, defects corrected) |

### `data/marlborough_college_1865_1993_annual.csv` (129 rows)

The College-only part of the series, same columns, before HadUK-Grid.

### `data/marlborough_trends_summary.json`

`series_end`, `temperature_column`, `rain_column`, `temperature_gap_years`, `rain_gap_years`; `trends` (per-decade straight-line trends with 95% ranges for Marlborough temperature, HadCET and rainfall over 1865–2025, 1921–2025 and 1961–2025, and sensitivity to the pre-1984 column); `normals` (30-year averages); `method`.

### `data/marlborough_trend_views.json`

Five trend views (see METHODS section 10). Top level: `about`, `method`, `years_used` (138), `cet_offset_c` (−0.46), `marlborough`, `cet`, `series`. Under `marlborough` and `cet`: `linear` (per decade, 95% range, R², lag-1), `smooth` (LOESS summary), `steps` (`k`, `breakpoints` with `first_year_of_new_segment`, `range90`, `jump`; `segments` with `start`, `end`, `n`, `mean`, `se`, `mean_range90`; `bic_by_k`, `by_k`, `min20`), `hinge` (`year`, `year_range90`, slopes before and after with 90% ranges, R²), `co2` (R², r, per doubling and its 95% range, R² for 1961–2025, fit coefficients), `comparison` (R², typical error, parameters, BIC per view). `series` has year-aligned arrays: `year`, `marlborough`, `cet`, `co2_ppm`, and the fitted curves under `fits_marlborough` and `fits_cet` (`linear`, `loess`, `running30`, `steps`, `hinge`, `co2fit`).

### `data/haduk_grid_marlborough_1km_monthly_1961_2025.csv` (780 rows)

Met Office HadUK-Grid v1.3.2.ceda, 1 km grid cell containing the College (OGL v3): `year`, `month`, `tasmax_c`, `tasmin_c`, `rainfall_mm`.

### `data/marlborough_maxmin_annual_1865_2025.csv` (161 rows)

Mean annual daily maximum and minimum temperature (°C), one row per year, blanks where there is no complete year. `year`; `tmax_c`, `tmin_c`: the College series as measured (Victorian tables, Monthly Weather Reports and MIDAS 00891 to 1993), then the HadUK-Grid cell plus the College offset from 1994; `source`: which of these each year comes from; `tmax_c_pre1984_site`, `tmin_c_pre1984_site`: the same with the 1984 site-move step removed (identical before 1984); `haduk_cell_tmax_c`, `haduk_cell_tmin_c`: the HadUK-Grid 1 km cell at the College, mean of the 12 monthly values, 1884–2025; `hadcet_tmax_c`, `hadcet_tmin_c`: Met Office HadCET annual means, 1878–2025.

### `data/marlborough_maxmin_summary.json`

Built with the file above: `overlap_stats` (College minus HadUK-Grid for `tmax` and `tmin`: offsets, `step_after_1984_c` and its standard error), `offsets_applied`, `step_removed_from_1984_readings`, `college_minus_haduk_by_era`, `period_means` (30-year means for each series), `changes_between_period_means`, `trends_c_per_decade` (slope with 95% range for maximum, minimum and the day-minus-night gap, for the grid cell, HadCET and the College series), `years_with_data` and a `note`.

### `data/haduk_grid_marlborough_1km_tasmax_tasmin_monthly_1884_2025.csv` (1,704 rows)

Monthly HadUK-Grid v1.3.2 values for the 1 km cell at the College: `year`, `month`, `tasmax_c`, `tasmin_c`. 1884–1960 from `scripts/download_haduk_maxmin_early.py`; 1961–2025 is the same as in `haduk_grid_marlborough_1km_monthly_1961_2025.csv`.

### `data/haduk_college_overlap_stats.json`

College vs HadUK-Grid over 1961–1993: `tmax`, `tmin`, `rain` (correlations and differences), `backtest_annual`, `offsets_applied` (tmax +0.03, tmin −0.006, rain ×1.0051), `column_datum_shift_vs_raw_c`, `grid`, `note`.

### `data/lyneham_calibration_results.json`

College against RAF Lyneham for 1966–1978 and the 1979–1983 bridge; the station and the calibration statistics.

## Modern-data audit

### `data/modern_data_audit.json`

Verified figures from the 28 December 2026 audit ([MODERN_DATA_AUDIT.md](MODERN_DATA_AUDIT.md)): the modern source and offsets; splice tests against HadCET; Marlborough-minus-HadCET period means; and the flowering-date comparisons used by figure 11. The annual series themselves stay in the master CSVs.

## Victorian records and Preston

Source: *Report of the Marlborough College Natural History Society*, 1865–1883, read from the Internet Archive scans (public domain).

### `data/marlborough_college_1865_1883_monthly.csv` (228 rows) and `..._annual.csv` (19 rows)

One row per month or year. Barometer: `barometer_datum`, `barom_in`, `barom_hpa`. Temperature (each with `_f` and `_c`): `tmax_abs`, `tmin_abs` (extremes), `tmax_mean`, `tmin_mean`, `tmean_maxmin` ((Tmax + Tmin) / 2), `tmean_adopted` (Preston's adopted mean), `dew_point`, `sun_max_mean`, `grass_min_mean`. Others: `humidity_pct`, `cloud_0_10`, `rain_days`, `rain_in`, `rain_mm`, wind (`wind_n` … `wind_nw`, `wind_calm`, `wind_miles`), `source_file` (the scan the row came from), `notes` (Victorian misprints kept as printed). Months add `month`, `month_name`.

### `data/marlborough_college_1865_1883.json`

The same tables with `metadata`, `years`, the 1865–1872 `general_summary_1865_1872` and the multi-year `rainfall_1864_1877_in` and `rain_days_1864_1877` tables. `data/marlborough_college_1865_1883_validation.json` has internal checks and comparisons with HadCET and HadUKP. `data/marlborough_college_nhs_survey.json` indexes the 11 report volumes surveyed (see also [marlborough_college_nhs_survey.md](marlborough_college_nhs_survey.md)).

### `data/preston_phenology_1865_1873.csv` (126 rows)

Preston published tables for 124 species, one table each, for 1865–1873 in *MCNHS Report No. 18* (pp. 96–166). This file is our transcription of first-flowering dates for 14 of those species. `preston_num`, `latin_name`, `common_name`, `guild`, `source_leaf` (scan leaf); `year`, `month`, `day`, `doy` (day of year); `preston_prev6wk_temp_f`/`_c`, `preston_prev6wk_rain_in_day`, `preston_prev6wk_rain_days` (Preston's own six-week summary before flowering); `mc_jf_c`, `mc_jfm_c`, `mc_fma_c`, `mc_mam_c` (College mean temperature for January–February, January–March, February–April, March–May). `data/preston_phenology_summary.json` has the per-species slopes (days per °C) and the ten-species spring composite.

### `data/preston_phenology_124_observations.csv` (1,116 rows) and `data/preston_phenology_124.xlsx`

All 124 of Preston's tables (*MCNHS Report No. 18*, Christmas 1873, tables on pp. 105–166), one row per species and year, 1865–1873, values as printed. Transcribed from the page images, with OCR only as a cross-check, from `data/reference/preston_1873_tables_transcription.txt` by `scripts/preston124/build_dataset.py`. Every year was checked against Preston's printed nine-year means, his printed variations from those means, his earliest and latest dates and their difference, and against other tables that share the same date (`scripts/preston124/parse_check.py`, `cross_check.py`). Misprints in his summary rows are recorded, not corrected. The table pages carry no printed number: `page` is the scan leaf minus 15, anchored by the printed p. 104 on leaf 119.

`table_no`, `page`, `ia_leaf`, `scan_url`; `latin_name_as_printed`, `common_name_as_printed`, `modern_name`; `year`; `first_flower_date` (ISO; blank where the original is blank), `month`, `day`, `doy` (day of year, leap years counted); `preston_query` (Y = Preston printed "?" before the date); `prev6wk_temp_f`/`_c`, `prev6wk_rain_in_per_day`/`_mm_per_day`, `prev6wk_rainy_days` (his six-week summaries before flowering); `printed_var_days`, `printed_var_temp_f`, `printed_var_rain_in`, `printed_var_rainy_days` (his printed variations from the nine-year means); `flowering_start`, `flowering_end`, `later_flowering` (his duration chart, 1869–1873 only; blank end = line drawn without an end date); `flag` (`doubtful`, `glyph_resolved` (a 3/8 glyph settled from his printed variation), `preston_query`, `doubtful_duration`, `missing`) and `flag_note`; `college_window_temp_c` (College adopted mean temperature over the 60 days ending on the species' nine-year mean date, weighted by days per month).

`data/preston_phenology_124_species.csv` (124 rows): Preston's printed averages, earliest, latest and difference; `modern_name` with `modern_name_source` (GBIF Backbone Taxonomy species match, queried 2 December 2026, or Stace (2019) *New Flora of the British Isles*, 4th ed., where GBIF matched only the genus or 1870s British usage differs) and `modern_name_note`; `sens_college_days_per_c` (least-squares days per °C against the College window; negative = earlier when warmer) with its 95% range, `r_college`, `p_college`, `n_college`; `sens_prev6wk_days_per_c` and `r_prev6wk` (against his own six-week means, shown for comparison only, because his window moves with the flowering date); `rank_most_responsive`; flag counts and `transcription_notes`. `data/preston_phenology_124_flags.csv` lists every flag and note. The workbook holds all three plus a README and a dictionary sheet; download copies are in `docs/data/`.

## MIDAS, Monthly Weather Reports and rural neighbours

Source: Met Office MIDAS Open `dataset-version-202607` (OGL v3) and Met Office *Monthly Weather Report* (OGL v3). Derived tables only; the raw daily files are not included.

- `data/midas_marlborough_monthly_1875_1996.csv` (965 rows): `year`, `month_num`, `temp_days` (daily values present), `avg_max_c`, `avg_min_c`, `mean_temp_c`, `rain_days_obs`, `rainfall_mm` (bug-corrected, day attribution as in METHODS section 3).
- `data/midas_marlborough_annual_1875_1996.csv` (84 rows): `year`, `temp_months`, `avg_max_c`, `avg_min_c`, `mean_temp_c`, `rain_months`, `rain_mm`, for years with data.
- `data/midas_master_analysis_results.json`: numbers behind the 1960 defect and the checks of MIDAS against the Victorian tables, WANHM and the 1979–83 bridge.
- `data/midas_marlborough_rural_neighbour_annual.csv` (81 rows): annual Tmax, Tmin and Tmean for Marlborough and for Larkhill, Porton, Lambourn, Letcombe Regis, Lacock and Leckford, the rural mean (`n_rural`, `rural_mean_*`), the differences (`marlborough_minus_rural_*`) and the same for the village-station subset (`n_villages`, `villages_mean_*`, `marlborough_minus_villages_*`).
- `data/midas_marlborough_fixed_effects_rural_1921_1996.csv` (76 rows): the fixed-effects composite: College (`mc_*`), composite (`rural_fe_*`), difference (`mc_minus_rural_*`, including `mc_minus_rural_dtr`, the diurnal range) and `lyneham_tmean`.
- `data/midas_rural_neighbours_audit.json`: `stations`, `pairwise` tests, `fixed_effects_offsets`, `fixed_effects_summary`.
- `data/mwr_marlborough_1884_1885_monthly.csv` (24 rows): `year`, `month`, `tmin_f`, `tmax_f`, `tmean_f`, `tmin_c`, `tmax_c`, `tmean_c`, `rain_in`, `rain_mm`, `sunshine_hr`, `source`. Temperatures are unreduced (the 0.369 °C Glaisher reduction is applied in the master).
- `data/mwr_marlborough_1905_1920_annual.csv` (16 rows): `year`, `tmax_f`, `tmin_f`, `tmean_f`, `tmax_c`, `tmin_c`, `tmean_c`, `abs_max_f`, `abs_min_f`, `rain_in`, `rain_mm`, `source`, `notes`.

## Reference data

All in `data/reference/`; third-party, kept for reproducibility and cited in METHODS.

- `hadcet_monthly.txt`: Met Office HadCET monthly mean temperature (OGL v3). `hadcet_maxtemp_monthly_totals.txt` and `hadcet_mintemp_monthly_totals.txt`: the matching monthly mean daily maximum and minimum, 1878 onward, as published (-99.9 marks a missing month). `HadEWP_monthly_totals.txt`, `HadSEEP_monthly_totals.txt`, `HadSWEP_monthly_totals.txt`, `HadCEP_monthly_totals.txt`: Met Office HadUKP regional monthly rainfall (OGL v3). Original text layout, one row per year, months and annual column.
- `ghcn_lyneham_UKE00102158.csv` (24,367 rows): NOAA GHCN-Daily for RAF Lyneham, as downloaded (`STATION`, `DATE`, `LATITUDE`, `LONGITUDE`, `ELEVATION`, `NAME`, `PRCP`, `SNWD`, `TMAX`, `TMIN` and their `_ATTRIBUTES`; temperatures and rainfall in tenths, as GHCN gives them).
- `lyneham_monthly_1960_2026.csv` (801 rows): monthly summary derived from it: `year`, `month_num`, `t_days`, `avg_max_c`, `avg_min_c`, `mean_temp_c`, `r_days`, `rainfall_mm`.
- `co2_annual_1865_2025.csv` (161 rows): `year`, `co2_ppm`, `source`. Law Dome ice-core spline (MacFarling Meure et al. 2006, via NOAA NCEI) to 1958; NOAA GML Mauna Loa annual mean from 1959.
- `rainfall_rescue/` (25 files): Rainfall Rescue transcriptions (Hawkins et al. 2022, CC BY 4.0) of the Met Office Ten-Year Sheets for Marlborough College and Marlborough–Mildenhall, one file per sheet page, monthly rainfall by year.
- `data/reference_midas_meta/`: MIDAS Open station metadata (`rain_station-metadata.csv`, `temp_station-metadata.csv`) and `capabilities/` (per-station capability files for the seven stations used), OGL v3.

## Charts and documents

`charts/` holds the figures: fig1 (WANHM heatmap), fig2 (WANHM validation), fig5 (annual series: College to 1993, HadUK-Grid 1 km cell from 1994), fig6 (Preston), fig7 (rural comparison), fig8 (warming rates), fig9 (trend views), fig10 (days and nights), fig11 (1994 splice against HadCET, and flowering-date warming). `VERIFY_SAMPLES.md` and `VERIFY_SAMPLES_auto.json` record spot checks of values against their sources. The report, bug report, survey and modern-data audit are in the top-level folder.
