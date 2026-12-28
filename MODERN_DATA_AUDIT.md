# Audit of the modern data, 1994–2025, and the flowering-date check

## Short answer

**Headline verdict.** From 1994 to 2025 the series is the Met Office HadUK-Grid 1 km cell at Marlborough College, not a College thermometer. The 1993/94 join is clean against HadCET, and flowering dates independently confirm spring warming of about 1–2 °C.

1. **What is added from 1994.** From **1994 to 2025** (32 years) the series is **Met Office HadUK-Grid v1.3.2, the 1 km grid cell containing Marlborough College**, not a modern station at the College. The College station (MIDAS 00891) has no complete year after 1993. The grid values get a small fixed offset from the 1961–1993 overlap: Tmax +0.03 °C, Tmin −0.006 °C, rainfall ×1.0051. The same join is used for the mean, maximum, minimum and rainfall series.
2. **Same measuring device? No, and it cannot be, because there is no longer a College instrument.** The old record is the College's own thermometers: an open **Glaisher stand** in the Victorian years, later a **Stevenson screen**, read as liquid-in-glass maximum and minimum thermometers. The modern values are a spatial interpolation of whatever stations surrounded Marlborough after 1993. Those are a mixture of manual liquid-in-glass and automatic platinum-resistance (PRT) stations, all in Stevenson-type screens. HadUK-Grid does not say which stations feed one cell in one year, so the modern instrument mix cannot be pinned down year by year from the repo.
3. **Adjusted? Only slightly, and not homogenised.** The Met Office says of HadUK-Grid: "No attempt was made to homogenise the input data." So the modern part is quality-controlled and gridded, but **not homogenised**. The repo's own adjustment is the tiny offset above, about **+0.013 °C** on the annual mean. It is not a reanalysis (not ERA5 or Open-Meteo). The old data is not entirely unadjusted either: the Victorian means are Preston's "adopted mean", already reduced from the Glaisher stand, and 1884–85 is reduced by 0.369 °C.
4. **Splice artefact at 1993/94? None detectable.** Across the join, Marlborough minus HadCET changes by −0.04 °C (10 complete years either side) and −0.02 °C (15 years), neither significant. The diurnal range changes by −0.06 °C. The real non-climatic steps are **inside the College record**: about +0.15 to +0.20 °C from 1984 (site or instrument change), and a Tmax jump of about +0.3 °C in 1990–93, which the repo flags and does not adjust. Because the offsets applied from 1994 were averaged over 1961–1993, the modern part sits about 0.05–0.08 °C above the pre-1984 College level. That is small next to the roughly 1.4 °C of warming since the 1860s.
5. **Flowering dates.** They independently confirm a large spring warming, of the order of 1–2 °C, and give no sign that the modern data exaggerates it. The JNCC UK Spring Index (11.4 days earlier, 1998–2025 against 1891–1947) implies about 1.3–2.5 °C of March–April warming; the Marlborough series shows +1.36 °C. Marlborough's own hawthorn and horse-chestnut (iNaturalist, 2016–2026) are 14–17 days earlier than in 1865–1908, implying about 1.4–1.7 °C against about 1.8 °C observed. Fitter & Fitter (2002) is consistent but loose. Büntgen et al. (2022)'s headline "a month earlier" (26 days) is inflated by a change in which species were recorded, so it should not be turned into a temperature.

![1994–2025 HadUK-Grid splice and flowering-date audit](charts/fig11_splice_and_phenology_audit.png)

## 1. What is in the repository

| Years | Temperature source in the master file | Notes |
| :--- | :--- | :--- |
| 1865–1883 | Marlborough College Natural History Society tables, Preston's **adopted mean** | Glaisher stand; adopted mean already corrected |
| 1884–1885 | Met Office Monthly Weather Report, Glaisher-reduced by 0.369 °C in the homogenised columns | `mean_temp_c_raw` keeps the unreduced value (9.48 and 8.51) |
| 1889–1893, 1905–1920, 1921–1993 | College: MIDAS Open 00891, plus MWR annual summaries for 1905–1920 | liquid-in-glass in Stevenson screen for most of this period |
| **1994–2025** | **Met Office HadUK-Grid, adjusted to Marlborough College** | 1 km cell at 51.416 N, 1.735 W |

- Station: MIDAS 00891 Marlborough, 51.416 N, 1.735 W, **129 m**, valid 1875–1996 in the metadata. Complete annual means stop at 1993; 1994–1996 have only partial months.
- Rainfall follows the same join: College and Rainfall Rescue to 1993, HadUK-Grid ×1.0051 from 1994.
- Maximum and minimum (`marlborough_maxmin_annual_1865_2025.csv`): College to 1993, then HadUK-Grid plus the same offsets. The file also carries the HadUK-Grid cell for 1884–2025 and HadCET max/min as parallel series.
- Historical flowering dates: Preston's tables for 124 species, 1865–1873, are in the weather repo. The phenology repo has 545 observations of 20 species, 1865–1883 and 1891–1908.

## 2. Measuring devices and stations

| | Old College record | Modern HadUK-Grid data (1994–2025) |
| :--- | :--- | :--- |
| What is measured | One site, Marlborough College, Kennet valley floor, 129 m | 1 km grid cell at the College location, interpolated from surrounding stations |
| Exposure | Glaisher stand (open) in the Victorian years; Stevenson screen later. The repo says that before 1921 the thermometers were not in a Stevenson screen | Stevenson-type screens at the contributing stations |
| Sensor | Liquid-in-glass maximum and minimum thermometers, read once a day | Mix of liquid-in-glass and automatic PRTs; the Met Office says PRTs are used at all automatic stations |
| Daily window | 09:00 to 09:00 readings | HadUK-Grid keeps the 09:00 convention for maxima and minima |
| Known site changes | 1984 step (about +0.15 °C); 1990–93 Tmax step (about +0.3 °C) | Station network changes year by year; not documented per cell |

Points that matter:

- **Glaisher stand.** The repo's own analysis finds raw (Tmax+Tmin)/2 in 1865–83 is 0.369 °C warmer than Preston's adopted mean, with the gap larger in summer. The adopted mean is used, so the early annual means are already on a Stevenson-like basis. The early **maximum and minimum** are *not* exposure-adjusted (METHODS, max/min limits).
- **PRT against liquid-in-glass.** PRTs respond faster than mercury thermometers, so swapping them can shift extremes slightly. Strangeways (2019, *Weather*) discusses designing electronic sensors that mimic the glass thermometers to avoid a discontinuity. A UK parallel-trial figure in °C is not quoted here. For monthly and annual means the effect is generally small, of the order of a tenth of a degree or less, but that is a general expectation, not a measured value for this cell.
- **Valley floor.** Against six rural neighbours the College nights average about 0.5 °C colder (cold-air pooling). A grid cell smooths local effects, which is why the overlap offset matters. In practice that offset is almost zero (−0.015 °C on the mean for 1961–83), so the cell represents the valley site well.
- **Elevation.** The neighbours named in the brief: Lyneham 145 m, Larkhill 132 m, College 129 m. The differences are small. The bigger contrast is valley floor against open plateau, which shows up in Tmin.

## 3. Adjustments and splice diagnostics

**Offsets applied from 1994** (checked in the data): master modern mean minus raw HadUK cell = +0.013 °C on average; Tmax +0.03 °C; Tmin −0.006 °C.

**Marlborough minus HadCET, period means (°C)**

| Period | Mean − CET | Tmax − CET max | Tmin − CET min | DTR difference |
| :--- | ---: | ---: | ---: | ---: |
| 1865–83 | −0.54 | +0.57 | −0.42 | +0.99 |
| 1905–20 | −0.49 | +0.37 | −1.35 | +1.71 |
| 1921–50 | −0.49 | +0.47 | −1.44 | +1.91 |
| 1961–83 | −0.52 | +0.13 | −1.17 | +1.31 |
| 1984–89 | −0.38 | +0.17 | −0.94 | +1.10 |
| 1990–93 | −0.25 | +0.48 | −0.99 | +1.47 |
| 1984–93 | −0.33 | +0.31 | −0.96 | +1.27 |
| **1994–2025 (HadUK)** | **−0.35** | **+0.31** | **−1.00** | **+1.30** |
| 1994–2010 | −0.39 | +0.26 | −1.04 | +1.30 |
| 2011–2025 | −0.30 | +0.36 | −0.95 | +1.31 |

Reading: the modern part continues the **1984–93** College level, not the 1961–83 level. Relative to 1961–83, Marlborough became about 0.17 °C warmer against CET, and it stayed there after 1994.

**Join tests**

- 10 complete years before 1994 (1983–1993, excluding the 1989 gap) against 10 years after (1994–2003), difference from CET: mean −0.035 °C (p = 0.45); Tmax −0.064 (p = 0.36); Tmin −0.001 (p = 0.99); DTR −0.063 (p = 0.62). The short answer rounds the mean change to −0.04 °C.
- 15 complete years either side: mean −0.017 °C (p = 0.63); Tmax +0.001; Tmin −0.031; DTR +0.032. The short answer rounds the mean change to −0.02 °C.
- Regression step at 1994, with a linear trend, 1961–2025, on the difference from CET: −0.15 ± 0.10 °C. This mostly reflects the warm 1984–93 College years ending, not a jump in the grid.
- Step at 1984, 1961–1993, difference from CET: mean +0.20 ± 0.10 °C.
- Pettitt test on the difference series puts its main change in the 1980s (1984–1988), not at 1994.

**Leftover College months after 1993** (not used in the series): College minus HadUK cell, 29 months in 1994–96, Tmax −0.05 °C, Tmin +0.31 °C, with a large scatter (sd 0.63 °C). In 1996 the College Tmin runs about +1 °C above the cell. The station was winding down, so leaving these years out is sensible.

**RAF Lyneham (GHCN-Daily), Marlborough minus Lyneham:** 1961–83 −0.35 °C; 1984–93 −0.20 °C; 1994–2010 −0.28 °C; 2011–2025 −0.32 °C. The modern part sits between the pre-1984 and 1984–93 College levels, closer to pre-1984.

**Spread:** the year-to-year scatter of the modern part matches CET. The sd of annual means is 0.48 °C for Marlborough and 0.51 °C for CET in 1994–2013. The modern DTR is much steadier than the College DTR of 1974–93 (sd 0.34 against 0.61), but CET DTR is similarly steady (0.33), so this is not a splice problem.

**Caveat the repo already makes:** HadUK-Grid used the College's own readings until it closed, so the close overlap agreement is not an independent test. After 1993 the cell depends on surrounding stations.

## 4. Flowering-date verification

Spring series used: College monthly means where they exist (Victorian adopted means; 1884–85 reduced by 0.369 °C; MIDAS), otherwise the HadUK-Grid cell. For January–April the College and the cell differ by −0.02 °C on average over 78 overlapping years.

**JNCC UK Spring Index** (2026 update; hawthorn, horse-chestnut, orange-tip, queen wasp). Flowering change: 11.4 days earlier, 1998–2025 vs 1891–1947. Sensitivity used: 4.5 d/°C (cool springs) to 8.5 d/°C (warm springs), March–April CET. Implied warming: 1.3–2.5 °C. Observed spring warming, Marlborough series: March–April **+1.36 °C**. HadCET: +1.28 °C.

**Fitter & Fitter 2002, Chinnor, Oxfordshire, 385 species.** Flowering change: 4.5 days earlier, 1991–2000 vs 1954–1990, averaged over all species, including many that did not change. Sensitivity used: 4–8 d/°C (assumed range). Implied warming: 0.6–1.1 °C. Observed spring warming, Marlborough series: January–April **+1.18 °C**. HadCET: +1.03 °C.

**Büntgen et al. 2022, UK, 406 species.** Flowering change: 26 days earlier, 1987–2019 vs 1753–1986; **17 days** for the 25 species recorded continuously in both periods; trees 15, shrubs 10, herbs 32. Sensitivity used: 5–8 d/°C. Implied warming: 2.1–5.2 °C (17 days at 8 d/°C up to 26 days at 5 d/°C). Observed spring warming, Marlborough series: January–April **+1.21 °C** (1865–1986 vs 1987–2019). HadCET: +1.05 °C.

**Marlborough hawthorn, historical 1865–1908 vs iNaturalist 2016–2026.** Flowering change: 16.9 days earlier (earliest record), 14.5 days (10th percentile). Sensitivity used: −10.1 d/°C, fitted on the historical years. Implied warming: 1.4–1.7 °C. Observed spring warming, Marlborough series: January–April **+1.8 °C**.

**Marlborough horse-chestnut.** Flowering change: 13.7 days (earliest), 11.4 days (10th percentile). Sensitivity used: −8.3 d/°C. Implied warming: 1.4–1.7 °C. Observed spring warming, Marlborough series: January–April **+1.9 °C**.

**Companion phenology dataset.** Tim’s full companion dataset and interactive explorer is [Marlborough Phenology Explorer & Spring 2027 Forecaster](https://timdaw37.github.io/marlborough-phenology/): 1865–1908 scan-verified observations against 2015–2026 Wiltshire iNaturalist, and the 162-year Marlborough Spring Index. Source repository: [github.com/TimDaw37/marlborough-phenology](https://github.com/TimDaw37/marlborough-phenology).

Notes:
- **Büntgen.** The 26-day figure compares all records before and after 1986, and the mix of species and seasons recorded changed. The paper's own subset of continuously recorded species gives 17 days. Even that implies more warming than the thermometers show, so Büntgen is treated as evidence of a large advance, not as a thermometer.
- **Fitter & Fitter.** The 4.5-day average covers all 385 species. The 16% that changed significantly advanced by 15 days. So 4.5 days understates the advance of responsive species, and the implied warming is a lower bound.
- **Marlborough iNaturalist.** These are opportunistic records, not a fixed survey. Several species (wood anemone, lesser celandine, coltsfoot, harebell) appear *later* than in Victorian times, which reflects recording effort rather than flowering. Hawthorn and horse-chestnut are conspicuous and well recorded, and the phenology repo reports that hawthorn's modern dates fall inside the historical model's prediction range. Treat the local comparison as supporting evidence only.
- **No modern Marlborough resurvey** of Preston's plots on the same method turned up in searching.

**Verdict:** the flowering evidence points to spring warming of roughly 1–2 °C since the late 19th or early 20th century. The spliced Marlborough series shows +1.4 °C for March–April (1891–1947 to 1998–2025) and +1.5 °C for January–April (1865–1908 to 1996–2025). That is consistent. Nothing in the flowering data suggests the HadUK-Grid extension overstates the warming. The possible offset of under 0.1 °C from carrying the 1984–93 College level forward is far too small for flowering dates to detect.

## 5. Conclusions

- The modern data is **not from the same instrument or even the same station**. It is a gridded estimate for the College site, built from surrounding stations.
- It is **not homogenised**. Its only adjustment is the repo's offset of about +0.01 °C on the mean.
- The **1993/94 join is clean** against HadCET and Lyneham.
- The known issues are **inside the College record**: the 1984 step and the 1990–93 Tmax step. The repo already flags both and offers a pre-1984 alternative series, which changes trends by under 0.01 °C per decade.
- If the modern part is wanted on the older College level, the repo's `*_pre1984_site` columns already do that, lowering 1994–2025 by about 0.04 °C.
- The post-1993 values are gridded estimates, not readings from a College thermometer.

How the series is built: [METHODS.md](METHODS.md). Column meanings: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## Notes on this audit

Read-only audit, 28 December 2026, of this repository at commit `4140f7b` (2 December 2026). The historical and modern CSV files were not changed. Related repository checked: [github.com/TimDaw37/marlborough-phenology](https://github.com/TimDaw37/marlborough-phenology) (commit `2bc1f24`, 8 December 2026), which holds the historical Marlborough flowering dates 1865–1908. The public explorer is [timdaw37.github.io/marlborough-phenology](https://timdaw37.github.io/marlborough-phenology/).

The three-panel chart is [charts/fig11_splice_and_phenology_audit.png](charts/fig11_splice_and_phenology_audit.png), drawn by `scripts/plot_fig11_splice_and_phenology_audit.py`. The verified diagnostics and flowering-date figures are in [data/modern_data_audit.json](data/modern_data_audit.json).
