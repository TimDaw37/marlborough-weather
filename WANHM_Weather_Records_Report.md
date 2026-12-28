# An Untapped County Climate Archive: The *Wiltshire Archaeological and Natural History Magazine* Weather Reports (1954–1978) in a Marlborough Instrumental and Phenological Perspective (1865–2025)

## Abstract

Between **1954 and 1978**, the Natural History Section of *The Wiltshire Archaeological and Natural History Magazine* (WANHM, Vols. 56–74) published an unbroken **25-year series of annual county weather reports**, compiled by two Marlborough College observers: **R. A. U. Jennings** (1954–1965) and **T. E. Rogers** (1966–1978). Although digitized through the Biodiversity Heritage Library (BHL) and Internet Archive, this series has remained virtually untapped because automated optical character recognition (OCR) destroys its symbolic anomaly tables and corrupts its numerical grids.

Through direct visual transcription of all 25 WANHM reports—framed and tested inside a newly assembled **Marlborough instrumental record (1865–2025; 138/161 observed temperature years and 157/161 rainfall years, continued from 1994 with Met Office HadUK-Grid adjusted to Marlborough College)** combining visually digitized Victorian *Marlborough College Natural History Society* (MCNHS) tables (1865–1883), official Met Office *Monthly Weather Reports* (1884–1885 and 1905–1920), Ed Hawkins' *Rainfall Rescue* Met Office Ten-Year Sheets (1886–1924), and Met Office CEDA MIDAS Open daily archives (`00891_marlborough`, 1875–1996)—this study establishes five principal conclusions:

1. **Quantitative rigour of WANHM:** Directly validated against Marlborough College's own Met Office MIDAS monthly records (*n* = 289 temperature / 284 rainfall months), the full 25-year WANHM symbolic series achieves Spearman **$\rho = 0.9025$ for temperature** and **$\rho = 0.9005$ for rainfall** (Rogers 1966–1978: $r = 0.932$ T / $0.919$ R; Jennings 1954–1965: $\rho = 0.873$ T / $0.862$ R).
2. **Archival rescue of official Met Office gaps and three MIDAS ingestion bugs:** Cross-checking WANHM and the Met Office Ten-Year Sheets against CEDA MIDAS `00891_marlborough` (`dataset-version-202607`) shows that WANHM preserves complete coverage where MIDAS has missing months (`1962–1964`, `1967`, `1968`, `1978`), while exposing **three unflagged archival rainfall bugs in MIDAS**—an omitted `×2.54` inch-to-millimetre conversion across **all 12 months of 1960** (`438.8 mm` stored vs. `43.71 in = 1,110.2 mm`) and **August 1932** (`26.2 mm` vs. `2.62 in = 66.5 mm`), plus a **30-day zero-fill corruption in June 1951** (`0.0 mm` vs. `0.95 in = 24.1 mm`).
3. **Irreplaceable county hydrology, ecology, and lived impacts:** Published directly alongside *Wiltshire Bird Notes* and *Wiltshire Plant Notes*, the WANHM narratives preserve chalk-aquifer recharge records, the drying of the River Kennet from source to Marlborough in 1976, agricultural shocks, mid-winter flowering anomalies, and contemporary 1970s climate-change commentary absent from raw instrumental spreadsheets.
4. **Victorian phenological validation:** Visually transcribing 14 iconic spring wildflowers and trees from **Rev. T. A. Preston's 1865–1873 MCNHS phenology tables** demonstrates a biological thermal advance of **−7.07 days per +1°C** ($r = -0.834$, $p = 0.0052$), providing independent ecological confirmation of the Victorian instrumental record. The 1984–1996 overlap between Marlborough College (MIDAS 00891) and Eric Gilbert's Windrush Weather station agrees closely (monthly temperature r ≈ 0.997, rainfall r ≈ 0.975) and was used only as an independent check. Thanks to Eric Gilbert, https://www.windrushweather.co.uk/.

5. **Warming, faster recently; no trend in rainfall:** Marlborough's annual mean temperature rose by **+0.10 °C per decade** over 1865–2025 (95% range +0.07 to +0.12; Central England Temperature +0.09), **+0.14** over 1921–2025 and **+0.31 °C per decade** over 1961–2025 (+0.23 to +0.38). The 30-year average was flat at about 9.0 °C from 1921–1950 to 1961–1990, then rose to 9.93 °C in 1991–2020. Rainfall shows no trend over any of these periods (1865–2025: −0.7 mm per decade, range −5.6 to +4.3); the WANHM years 1966–1978 were a dry spell within it.


---

## 1. Anatomy of an Untapped Resource: The WANHM Weather Series (1954–1978)

### 1.1 Scope, Provenance, and Three Evolutionary Phases

A systematic survey of all 110 digitized volumes of *The Wiltshire Archaeological and Natural History Magazine* in the BHL/Internet Archive collection (Vols. 1–106, 1854–2013) confirms that the regular annual county weather report ran continuously for **25 weather years (1954–1978)** before terminating abruptly in Vol. 75 (1980) with a single-line notice: *"Editorial note: the Weather Report for 1979 has been held over."* No subsequent annual weather reports appeared in Vols. 76–106 (1981–2013). Earlier volumes (Vols. 1–55) contained only occasional standalone contributions—such as Rev. A. C. Smith's account of the December 1859 Wiltshire tornado (1860) and his essays on Wiltshire weather-lore (1875)—together with brief review digests of the *Marlborough College Natural History Society* annual reports.

Across its 25-year run, the quantitative structure of the WANHM weather reports evolved through **three distinct phases**, anchored throughout to the **Marlborough College** meteorological station (founded in 1864/1865 by Rev. T. A. Preston, with sunshine recording added in 1882):

| Phase | Years | WANHM Vols. | Author | Structured Table Contents | Narrative & Prose Numbers |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Symbolic-Qualitative** | **1954–1965** (12 yrs) | Vols. 56–61 | R. A. U. Jennings | 12-month symbolic anomaly grid (`---` to `+++`) for Temp (T), Rain (R), Sun (S) + per-month verbal gloss + Whole Year row (from 1956). No annual numerical totals. | Selective prose benchmarks: e.g. `+11%` rain (1954), `−25%` rain (1955), `>200` rain days (1958), `~100` sunless days (1960), `6` days `>80°F` in Jun 1957. |
| **Phase 2: Annual Instrumental** | **1966–1975** (10 yrs) | Vols. 62–71 | T. E. Rogers | 12-month symbolic T, R, S grid **plus** printed annual Marlborough numerical totals and long-term averages (`°F`/`in`/`hrs` 1966–70; metric + imperial from 1971). | Rich extremes & dates: annual max/min temperatures, seasonal rainfall totals, rain-day and frost counts, snow depths, RAF Lyneham storm comparisons. |
| **Phase 3: Full Monthly Instrumental** | **1976–1978** (3 yrs) | Vols. 72–74 | T. E. Rogers | Symbolic grid + annual totals **plus** two full 12-month numerical tables: (1) Av. Max, Av. Min, Mean, Air Frost Days, Abs. Max/Min, 112–114 yr Mean Temp; (2) Rain Days, Rainfall (mm), 112–114 yr Mean Rain, Sunshine (hrs), Sunless Days (1976–77), 93–95 yr Mean Sun. | Includes two embedded multi-year summaries: **1969–1976** 8-year Marlborough rainfall (`5,854.6 mm`) and **1968–1977** 10-year annual deviations (`+2.2°C`, `−618 mm`, `+500 hrs`). |

![25-Year Monthly Heatmap of WANHM Weather Records (1954–1978)](charts/fig1_wanham_monthly_heatmap_1954_1978.png)

### 1.2 Archival Traps That Have Kept the Series Invisible to Automated Mining

Four concrete technical hazards explain why these reports have remained unused in digital climate syntheses—and why direct visual transcription from the original page scans was essential:

1. **Catastrophic OCR destruction of symbolic and numerical tables:** In BHL's `_djvu.txt` files, `+`, `-`, and `O` grid symbols dissolve into gibberish (`fo)`, `(e)`, `sheats`, `Taste`), while the 1976–1978 monthly numerical tables suffer frequent decimal and digit corruption (`17.7` → `E27`, `15.12` → `£5.12`, `830.1` → `30.1`). Every value in the present study was transcribed directly from high-resolution Internet Archive page scans.
2. **The 1954–1955 Rainfall sign reversal:** In 1954 and 1955, Jennings defined `+` as *"better than normal"* and `-` as *"worse"*—so `+` in the Rainfall column denoted a **drier** month. After readers reported confusion, he inverted the rule from 1956 onward so that `+` always meant **excess** (wetter, warmer, sunnier). Unstandardized ingestion silently inverts the rainfall history of 1954–1955.
3. **Unannounced column-order swaps (`R, T, S` vs. `T, R, S`):** While 1954–1958 and 1960–1961 print columns in `T, R, S` order, **1959 and 1962–1965 silently swap the first two columns to `R, T, S`**.
4. **Unmentioned triple-extreme notation (`+++` / `---`) and four original print errors:** Although printed legends define only single and double signs (`+`/`++`, `-`/`--`), extreme months from 1960 onward (e.g. Oct 1960 deluge `+++`, Jul 1964 drought `---`, Jun–Jul 1976 heatwave `+++`) print **triple signs**. Visual verification also isolated four genuine typesetting errors in the original printed journals (preserved verbatim and flagged in our published CSVs):
   - **1974 (Vol. 70, p. 13):** The typesetter printed `O` for all 12 months under Sunshine despite prose praising April–May as the sunniest since 1959 and reporting an annual sunshine surplus of `+60.4 hrs`.
   - **1977 (Vol. 73, p. 20):** Table headers print *"Mean for 133 years"* (typographical error for **113** years); July Abs. Max prints `25.6°C` whereas Whole Year Max and p. 19 prose confirm `26.6°C (80°F)` on 5 July.
   - **1978 (Vol. 74, p. 22):** Whole Year Abs. Max prints `25.3°C` (July) despite May printing `25.9°C`; monthly sunshine totals sum to `1,387.8 hrs` vs. printed Whole Year `1,384 hrs` (Jan–Mar and Sep–Dec sunshine were estimated with RAF Lyneham).

### 1.3 Value Beyond Instrumental Spreadsheets: Coupled Hydrological, Ecological & Social Chronicles

What elevates the WANHM reports from a regional summary into an **irreplaceable county archive** is their synthesis of instrumental weather with **Wiltshire's chalk hydrology, agriculture, botany, and lived social impacts**, printed immediately ahead of *Wiltshire Bird Notes*, *Wiltshire Plant Notes*, and the *Entomological Reports*:

- **Chalk-aquifer recharge and river-head failure:** Sitting directly on the Wiltshire chalk, both authors tracked winter aquifer recharge closely—calling January 1956 rain *"a blessing to the springs,"* warning in 1964 that winter drought *"may cause trouble with wells and springs on the chalk uplands,"* welcoming December 1965 rain as *"a godsend to the chalk springs,"* reporting in 1973 that *"some of the seasonal chalk springs in North Wiltshire failed altogether,"* and recording in 1976 that the River Kennet was **"virtually dry from its source down to Marlborough"** from February until December, an event thought to have happened only once before, in 1921.
- **Phenology and garden botany:** Roses blooming nearly to Christmas on the exposed chalk in 1956 and into January 1959; winter aconites in fat bud in Marlborough before New Year 1956; dahlias, gladioli, and comfrey still flowering in mid-November 1963; sharp late-May 1961 frosts blackening potato haulms; and cold springs retarding upland gardens in 1956, 1974, and 1975.
- **Agriculture, infrastructure, and social memory:** Jennings' striking ecological-agricultural note in 1955 that *"the warmth and sunshine of August, and the myxomatosis, produced a bountiful harvest"*; harvest dragging into October in 1958 despite unremarkable rainfall totals (*"shows how misleading bare figures can be"*); lodged corn in 1965; *"the astronomic rise in potato prices"* after the 1975 drought; the 1976 *"Save It"* water campaign followed by December plumbing freezes (`−13.3°C`); skating at both ends of 1963; and direct comparisons of the 1962/63 freeze with the 1881 snowdrifts and 1947 fuel crisis.
- **Early contemporary climate-change debate:** In **1973**, after five consecutive dry years, Rogers explicitly asked: *"Could it be that we are witnessing a distinct change in our climate?"*—only to remark wryly in **1974** that *"hardly had the ink dried before the skies opened"*—before publishing a 10-year anomaly balance in **1977** (`1968–1977: +2.2°C, −618 mm, +500 hrs`) warning that depleted chalk water tables left public supply vulnerable to even a moderate future drought.

---

## 2. Quantitative Validation of the WANHM Records (1954–1978)

To establish whether WANHM's symbolic grids and prose claims are quantitatively trustworthy rather than impressionistic commentary, we validated all 300 monthly observations against four independent instrumental benchmarks: (i) Rogers' own 1976–1978 monthly numerical tables, (ii) **Marlborough College's underlying Met Office CEDA MIDAS Open record (`00891_marlborough`)**, (iii) **Met Office HadCET** (Central England Temperature, 1659–present) and **HadUKP** (`HadSEEP` / `HadSWEP`, 1873–present), and (iv) **NOAA GHCN-Daily RAF Lyneham** (`UKE00102158`, 13 miles NW, 1960–2026).

![Quantitative Validation of WANHM Symbolic and Annual Records](charts/fig2_wanham_validation_calibration.png)

### 2.1 Internal Calibration of the Symbolic Anomaly Scale (1976–1978, *n* = 36 months)

Comparing Rogers' 1976–1978 symbolic scores (`−3` to `+3`) against the exact monthly instrumental anomalies printed on the facing pages yields razor-sharp empirical thresholds:

| Variable | Pearson *r* | Spearman *ρ* | *t*-statistic | Calibrated Empirical Thresholds (Rogers, 1976–1978) |
| :--- | ---: | ---: | ---: | :--- |
| **Temperature (`score_T` vs. °C anom)** | **0.971** | **0.977** | 23.79 | **`O`**: `−0.58` to `+0.45°C` \| **`±`**: `±0.54` to `±1.13°C` \| **`±±`**: `±1.24` to `±2.15°C` \| **`+++`**: `+2.53` to `+2.90°C` (**zero bin overlap**) |
| **Rainfall (`score_R` vs. % of avg)** | **0.969** | **0.972** | 22.96 | **`---`**: `6–22%` \| **`--`**: `19–49%` \| **`-`**: `53–67%` \| **`O`**: `81–124%` \| **`++`**: `136–180%` \| **`+++`**: `162–220%` |
| **Sunshine (`score_S` vs. % of avg)** | **0.907** | **0.898** | 12.58 | **`--`**: `58–72%` \| **`-`**: `61–85%` \| **`O`**: `87–133%` \| **`+`**: `116–153%` \| **`++`**: `132–148%` \| **`+++`**: `161–188%` |

Across all 13 years of Rogers' tenure (**1966–1978**, *n* = 13), summing the 12 monthly symbolic scores reproduces Marlborough College's published annual instrumental anomalies at **Temperature $r = 0.904$**, **Rainfall $r = 0.954$**, and **Sunshine $r = 0.979$** (*n* = 12, excluding the 1974 typesetter-error year).

### 2.2 External & Direct Same-Station Validation (1954–1978, *n* = 300 months)

| Subset / Validation Test | *n* (months) | Temp (*r* / *ρ*) | Rain (*r* / *ρ*) | Key Diagnostic Finding |
| :--- | ---: | ---: | ---: | :--- |
| **1954–1955 RAW (un-inverted) vs. HadCET / HadUKP** | 24 | `+0.857` / `+0.864` | **`−0.796`** / `−0.845` | Empirically proves `+` meant *drier* ("better") in 1954–55 |
| **1954–1955 Standardized vs. HadCET / HadUKP** | 24 | `+0.857` / `+0.864` | **`+0.796`** / `+0.845` | Exact sign flip restores high positive skill |
| **1959 & 1962–65 Column-Swap Proof vs. HadCET / HadUKP** | 60 | **`+0.783`** *(if swapped: `+0.131`)* | **`+0.867`** *(if swapped: `+0.073`)* | Proves visual alignment of `R, T, S` columns is essential |
| **Jennings Era (1954–1965) vs. HadCET / HadUKP** | 144 | **`+0.797`** / **`+0.851`** | **`+0.842`** / **`+0.862`** | High quantitative validity despite zero printed monthly figures |
| **Rogers Era (1966–1978) vs. HadCET / HadUKP** | 156 | **`+0.894`** / **`+0.899`** | **`+0.892`** / **`+0.897`** | Tighter step thresholds (`+++`/`---`) boost skill to ~0.90 |
| **Full 25-Year WANHM (1954–1978) vs. HadCET / HadUKP** | **300** | **`+0.824`** / **`+0.869`** | **`+0.866`** / **`+0.880`** | **Validated county-scale monthly climate proxy** |
| **Direct vs. Marlborough College MIDAS — Jennings (1954–65)** | 133 T / 134 R | **`+0.795`** / **`+0.873`** | **`+0.837`** / **`+0.862`** | Direct same-station validation of Jennings' symbolic scores |
| **Direct vs. Marlborough College MIDAS — Rogers (1966–78)** | 156 T / 150 R | **`+0.932`** / **`+0.935`** | **`+0.919`** / **`+0.930`** | Direct same-station validation exceeds **0.93** |
| **Direct vs. Marlborough College MIDAS — Full 1954–1978** | **289 T / 284 R** | **`+0.839`** / **`+0.903`** | **`+0.878`** / **`+0.901`** | **Both Temp & Rain exceed $\rho = 0.90$ vs. underlying station** |

### 2.3 Verification of WANHM Prose Superlatives Against Century-Scale Records

Testing Jennings' and Rogers' historical extreme claims against 114 years of HadCET (1865–1978) and 106 years of HadSEEP (1873–1978) confirms exceptional accuracy: **January 1963** (*"coldest in the last 100 years"*, **Rank #1/114** in HadCET at `−2.10°C`); **March 1957** (*"warmest for more than 90 years"*, **Rank #1/114**, `9.20°C`); **September 1959** (*"driest on record"*, **Rank #1/106** in HadSEEP, `3.0 mm`); **October 1969** (*"0.20 in, driest October since 1865"*, **Rank #1/106**, `4.8 mm`); **July 1976** (**Rank #1/114** hottest July, `18.60°C`); **October 1978** (*"driest Aug–Oct since 1865"*, **Rank #2/106** October, `5.2 mm`, Marlborough `4.6 mm`); and **February 1956** (*"lower mean than any in the past century other than 1895 and 1947"*, **Rank #4/114**, `−0.20°C`).

---

## 3. Reconstructing the Marlborough Instrumental Setting (1865–1993)

To situate the 1954–1978 WANHM window inside Marlborough's complete instrumental history, five overlapping archival sources were audited, cross-verified, and homogenized onto a single Marlborough College Stevenson-screen baseline (`51.416°N, 1.735°W`, OS `SU185686`, `129 m` ASL).

### 3.1 Victorian Anchor (1865–1885): Digitized MCNHS Tables & Met Office *Monthly Weather Reports*

1. **1865–1883 Victorian *Marlborough College NHS* Reports (visually digitized):** An audit of all 11 Google Books / Internet Archive scans of the *Report of the Marlborough College Natural History Society* ([marlborough_college_nhs_survey.md](marlborough_college_nhs_survey.md)) revealed that Archive.org's volume labels claiming `nos. 45–105 (1896–1965)` are systematically scrambled—all 11 scans actually span **1865–1883**. Rotating all 19 sideways annual summary foldouts upright and visually transcribing 21+ variables yields **228 monthly rows and 19 annual summaries** with **0 hard errors** across both the independent **1865–1872 General Summary** and all **338 entries** of the **1864–1877 multi-year rainfall and rain-days tables** (preserving four genuine original Victorian print quirks verbatim). On the sole Victorian year held by CEDA MIDAS (**1875**), our visually digitized table agrees with MIDAS to **`−0.003°C` (Tmax), `+0.003°C` (Tmin), `+0.003°C` (`(Tmax+Tmin)/2`)**, and **`1.2 mm` out of `1,008.4 mm` rainfall**—while recovering **18 Victorian years (`1865–1874`, `1876–1883`) completely absent from CEDA MIDAS**.
2. **Glaisher-stand homogenization finding:** Raw `(Tmax+Tmin)/2` at Marlborough College in 1865–1883 sits `+0.369°C` warmer than Rev. T. A. Preston's published *Adopted Mean*, following a textbook open **Glaisher thermometer stand** radiative curve (`+0.158°C` DJF winter rising to **`+0.560°C`** JJA summer). By applying Glaisher's Greenwich diurnal-range reductions to publish the *Adopted Mean*, Preston brought Marlborough's 1865–1883 offset against HadCET to **`−0.543°C`** ($r = 0.9944$ monthly, $0.9444$ deseasonalized)—matching modern Stevenson-screen Marlborough College (`−0.517°C` in 1966–1978 MIDAS; `−0.545°C` in WANHM; `−0.570°C` across 1865–1978) to within `0.02°C`.
3. **1884–1885 Met Office *Monthly Weather Report* Table II (newly recovered):** Extracting all 24 monthly Table II rows from the Met Office National Meteorological Library & Archive (`digital.nmla.metoffice.gov.uk`, `MWR_1884` & `MWR_1885`) extends Preston's uninterrupted early-Victorian series right to his departure from Marlborough College at the end of 1885 (`1884: 9.09°C` Glaisher-reduced / `689.1 mm`; `1885: 8.13°C` / `813.3 mm`, `1,258` & `1,418` sunshine hours). Tellingly, raw MWR `(Tmax+Tmin)/2` in 1884–1885 sits `+0.30°C` warmer vs. HadCET (`−0.225°C`) than 1865–1883 Adopted Mean (`−0.522°C`) and 1889–1893 MIDAS (`−0.535°C`), confirming that Preston's Glaisher stand remained in use through 1885; applying the exact `−0.369°C` Glaisher reduction aligns 1884–1885 seamlessly (`−0.594°C` vs. HadCET). Marlborough then disappears from MWR in January 1886—the exact month Marlborough's Ten-Year rainfall sheet also pauses for two months following Preston's move to Thurcaston, Leicestershire.

### 3.2 Closing the Pre-1921 Gap (1886–1920): Met Office *Monthly Weather Reports* & *Rainfall Rescue*

Because CEDA MIDAS `00891_marlborough` holds only `1875`, `1889–1890`, `1892–1893`, and `1921–1996` (leaving a 32-year pre-1921 gap), two official Met Office archival sources were mined to close nearly the entire gap:

- **1905–1920 Annual Mean Temperatures (16 consecutive years visually verified from Met Office MWR Annual Summaries):** Marlborough reappears in the *Monthly Weather Report* Annual Summary tables (Table XXVI / Table B / Table III, `424 ft = 129 m` ASL) in 1903–1904 (rain/sunshine only) and with full annual Mean Max, Mean Min, Mean Temperature, Extremes, Rainfall, and Sunshine from **1905 through 1920**. Visually transcribing all 16 annual tables (`0` arithmetic mismatches between `(Max+Min)/2` and printed Mean) yields an **1889–1920 / 1905–1920** offset vs. HadCET of **`−0.489°C`**, matching 1921–1953 MIDAS (`−0.493°C`) to **`0.004°C`**! Notable recovered Edwardian/WWI extremes include the **1909 March freeze (`0°F / −17.8°C` on 3 March; annual mean `8.00°C`, 3rd coldest in the 1865–2025 series)**, the **1911 heatwave (`96°F / 35.6°C` on 9 August; `1,670` sunshine hours; annual mean `9.61°C`)**, and the cold war winter of **1917 (`8.06°C`, `4°F / −15.6°C`)**. Only 15 pre-1905 years (`1886–1888`, `1891`, `1894–1904`) remain absent from digitized MWR and MIDAS holdings (published originally in the Royal Meteorological Society's *Meteorological Record*, 1881–1911, not yet digitized online).
- **1886–1920 & 1924 Rainfall (100% closed via Ed Hawkins' *Rainfall Rescue* Met Office Ten-Year Sheets):** Official Met Office National Meteorological Archive Ten-Year Sheets for **Marlborough College (Station 1530, `SU185686`)** provide unbroken monthly rainfall from **March 1886 through 1960** (except a single blank cell for February 1900). The neighbouring **Marlborough–Mildenhall** gauge (`SU209694`, 2.5 km east, `456 ft` vs. `450 ft`) overlaps Marlborough College for **54 complete years (1866–1924)** at **$r = 0.9781$ monthly** (*n* = 648 months) and **$r = 0.9666$ annually** (`College / Mildenhall = 1.0476`, scaled annual MAE `30.5 mm`), cleanly bridging the three missing monthly cells (`Jan–Feb 1886` and `Feb 1900`). This lifts Marlborough's observed rainfall coverage in the College years 1865–1993 to **125 of 129 years** (157 of 161 for 1865–2025)—including an unbroken **97-year run from 1865 to 1961**—and recovers the wettest year in that series: **1903 (`44.50 in = 1,130.3 mm`)**.

### 3.3 Forensic Audit of CEDA MIDAS Open `00891_marlborough` (1875–1996): Three Proven Archival Defects

Downloading and auditing all 81 daily-temperature and 84 daily-rainfall BADC-CSV files of Met Office MIDAS Open (`dataset-version-202607`, created `2026-07-13`, `src_id = 891`, `id = 266475`) against all **514 overlapping months (1889–1960)** of the official Met Office Ten-Year Sheets uncovered two critical methodological and data-quality findings (detailed in our standalone bug report, [CEDA_MIDAS_00891_Marlborough_Bug_Report.md](CEDA_MIDAS_00891_Marlborough_Bug_Report.md)):

1. **Rainfall-day attribution (`ob_date - 1 day`):** In MIDAS `DLY3208` (`ob_end_ctime = 900`), `ob_date` records the morning *reading date* (09:00 UTC), so rain measured on 1 January fell on 31 December. Attributing each observation to `ob_date - 1 day` reduces monthly mean absolute error against the official Ten-Year Sheets across 514 months from `4.26 mm` to **`0.51 mm`** (typically `±0.1 mm` rounding).
2. **Three unflagged MIDAS rainfall ingestion defects (all carrying passing QC flag `prcp_amt_q ∈ {0, 10000}`):**
   - **Defect A — Full Year 1960 (`..._qcv-1_1960.csv`, omitted `×2.54` inch-to-mm conversion):** Daily rainfall originally recorded in hundredths of an inch (`0.01 in`) was divided by `10` and stored directly as `mm` (`10 × inches`). Ten of twelve months match the official Ten-Year Sheet (`TYRain_1951-1960_09_pt1-page-166`) to four significant figures at **`ratio = 0.39370 = 1/2.54`** (e.g. Jan `44.0 mm` vs. `4.40 in`, Feb `22.2` vs. `2.22`, Apr `17.5` vs. `1.75`, May `14.3` vs. `1.43`, Jun `35.5` vs. `3.55`, Aug `36.1` vs. `3.61`, Sep `35.4` vs. `3.54`, Nov `49.1` vs. `4.91`, Dec `48.0` vs. `4.80`), turning one of Wiltshire's wettest years (**`43.71 in = 1,110.2 mm`**, corroborated by RAF Lyneham `931.3 mm`, HadSEEP `1,034.2 mm`, and WANHM Vol. 58) into an erroneous **`438.8 mm`** (`441.9 mm` by `ob_date`).
   - **Defect B — August 1932 (`..._qcv-1_1932.csv`, identical omitted `×2.54` conversion):** August 1932 sums to **`26.2 mm`** (`prcp_amt_q = 0`), whereas `TYRain_1931-1940_10_pt1-page-053` records **`2.62 in (66.5 mm)`**—an exact `0.39370 = 1/2.54` match.
   - **Defect C — June 1951 (`..._qcv-1_1951.csv`, 30-day zero-fill corruption):** Every day from `1951-06-01` through `1951-06-30` is stored as `prcp_amt = 0.0` (`prcp_amt_q = 0`, total **`0.0 mm`**), whereas `TYRain_1951-1960_09_pt1-page-166` records **`0.95 in (24.1 mm)`**.
3. **WANHM fills MIDAS gaps during 1954–1978:** MIDAS `00891` is missing key months during 1962–1964 (including 5 months of the 1963 Big Freeze) and incomplete for rainfall in 1967, 1968, and 1978—precisely where WANHM preserves complete 12-month coverage (`1967: 910.6 mm`, `1968: 891.5 mm`, `1978: 685.7 mm`). Conversely, MIDAS supplies exact daily College totals for the 1979–1983 post-WANHM gap (`1979: 8.27°C / 876.0 mm`, confirming our independent RAF Lyneham bridge to `MAE = 0.050°C`).

### 3.4 Independent check against a neighbouring Marlborough station (1984–1996)

The 1984–1996 overlap between Marlborough College (MIDAS 00891) and Eric Gilbert's Windrush Weather station agrees closely (monthly temperature r ≈ 0.997, rainfall r ≈ 0.975) and was used only as an independent check. Thanks to Eric Gilbert, https://www.windrushweather.co.uk/.

### 3.5 Six-Station Rural MIDAS Audit (1921–1996): Testing for Urban Heat Island Drift & Site Changepoints

Because Marlborough is a historic market town and RAF Lyneham is an active airfield, an essential peer-review check is whether Marlborough College's 20th-century warming could be inflated by local urbanization (Urban Heat Island, UHI) or unrecorded station moves. Six non-airfield rural Met Office MIDAS Open stations within 40 km—**Larkhill** (`00888`, 24.3 km S, 132 m, open Salisbury Plain downland, 1921–1994), **Porton** (`00892`, 32.1 km S, 111 m, Porton Down, 1921–1979), **Lambourn** (`00819`, 21.4 km NE, 192 m, 1974–1995), **Letcombe Regis** (`00820`, 26.3 km NE, 107 m, 1961–1984), **Lacock** (`00883`, 26.4 km W, 49 m, 1959–1996), and **Leckford** (`00852`, 38.4 km SE, 117 m, 1959–1996)—were combined using a **least-squares fixed-effects model** ($Y_{i,t} = \alpha_i + \mu_t + \varepsilon_{i,t}$) that removes station-membership composition bias across 1921–1996 ([midas_marlborough_fixed_effects_rural_1921_1996.csv](data/midas_marlborough_fixed_effects_rural_1921_1996.csv)):

![Six-Station Rural MIDAS Audit (1921–1996): Testing Marlborough for Urban Heat Island & Site Homogeneity](charts/fig7_rural_uhi_homogenization_1921_1996.png)

| Diagnostic Test (`Marlborough College − Reference`) | Span (*n* yrs) | Mean `ΔTmax` / `ΔTmin` / `ΔTmean` | Linear Drift (`°C/dec`, *p*) | SNHT Max Changepoint |
| :--- | :--- | ---: | :--- | :--- |
| **vs. Composition-Free 6-Station Rural Composite** | **1921–1993 (67)** | `+0.10` / **`−0.54`** / `−0.22°C` | **`ΔTmin = +0.002`** (*p* = 0.88, **zero UHI**)<br>`ΔTmax = −0.049` (*p* = 0.0001)<br>`ΔTmean = −0.024` (*p* = 0.002) | `Tmax`: *T* = 32.7 at **1965** (`−0.33°C`)<br>`Tmean`: *T* = 21.1 at **1955** (`−0.15°C`) |
| **vs. Open Salisbury Plain (Larkhill, 132 m)** | **1921–1979 (53)** | `+0.10` / **`−0.80`** / `−0.35°C` | **`ΔTmin = +0.012`** (*p* = 0.52, flat in all 4 seasons: DJF `−0.01`, JJA `+0.02`, SON `+0.02`) | `Tmax`: *T* = 38.4 at **1966** (`−0.49°C`) |
| **vs. Modern Rural Composite (excl. 1990–93)** | **1959–1988 (27)** | `−0.11` / `−0.53` / `−0.32°C` | `ΔTmean = +0.035` (*p* = 0.18, non-sig.) | `Tmean`: *T* = 3.8 (no step) |
| **vs. Modern Rural Composite (incl. 1990–93)** | **1959–1993 (31)** | `−0.07` / `−0.53` / `−0.30°C` | `ΔTmean = +0.055` (*p* = 0.017, driven by 1990–93) | **`Tmax`: *T* = 14.9 at 1990 (`+0.37°C`)** *(confirmed independently at Lambourn `+0.39`, Lacock `+0.34`, Leckford `+0.42°C`)* |

Four decisive homogenization conclusions follow from this six-station rural audit:
1. **Zero Urban Heat Island warming at Marlborough College (1921–1993):** Night-time minima—the primary physical signature of urbanization—show literally zero drift against the rural composite (`+0.002°C/decade`, *p* = 0.88) and remain flat across all four seasons against open Salisbury Plain at Larkhill (1921–1980). Instead, Marlborough exhibits persistent **Kennet valley-floor cold-air pooling** (`Tmin` `−0.54°C` below the 6-station rural mean and `−0.80°C` below Larkhill, reaching `−1.17°C` on calm autumn nights). Over 1921–1993, Marlborough's annual mean actually cooled slightly (`−0.024°C/decade`) relative to rural Wiltshire—the exact opposite of UHI contamination.
2. **Two subtle non-climatic `Tmax` shifts at Marlborough College (`1955–1966` and `1990–1993`):** Pairwise SNHT changepoint testing isolates a modest mid-century cooling of Marlborough College's daytime `Tmax` between 1954 and 1966 (`−0.33°C`, pulling `MC − Rural` `Tmean` from `−0.14°C` in 1921–1954 to a rock-steady `−0.32°C` across 1955–1983, including the entire Rogers WANHM era), followed by a sharp **`+0.37°C` jump in Marlborough College `Tmax` during 1990–1993** detected simultaneously against all three active village stations (Lambourn `+0.385°C`, Lacock `+0.335°C`, Leckford `+0.415°C`) just before the College station closed.
3. **Independent vindication of the Pre-1984 Datum:** Triangulating **RAF Lyneham** against the 6-station rural composite confirms **zero 1984 step at Lyneham** (`1966–78: +0.021°C`, `1979–83: −0.002°C`, `1984–88: +0.015°C`), confirming that our Pre-1984 College datum is completely free of airfield or urban drift.
4. **Further corroboration of the 1960 MIDAS rainfall bug:** Scanning all six rural neighbours confirms that the 1960 (`1/2.54`) and June 1951 (`0.0 mm`) defects are **strictly isolated to `00891_marlborough`**, while neighbouring **Porton (`1,107.4 mm`)** and **Larkhill (`1,058.1 mm`)** in MIDAS directly corroborate Marlborough's true Ten-Year Sheet total (`1,110.2 mm`) in 1960.

---

## 4. Victorian Ecological Validation: Rev. T. A. Preston's Marlborough Phenology Tables (1865–1873)

Before modern climate science formalized biological phenology as an independent thermometer, **Rev. T. A. Preston** at Marlborough College published a 71-page appendix in *Report of the Marlborough College Natural History Society, No. 18* (Christmas 1873, pp. 96–166; `reportmarlborou01unkngoog`), tabulating **nine consecutive years (1865–1873) of first-flowering dates** for **124 wildflower and woody species** alongside hand-calculated 6-week antecedent mean temperature, daily rainfall, and rain-day totals. In his preface (p. 96), Preston dryly noted the immense clerical labour behind this pioneering work: *"each one of the Tables involves calculations requiring over 150,000 figures, the whole 124 Tables, therefore, requiring nearly **twenty million figures**."*

Visually transcribing **14 iconic British spring wildflowers and trees** (spanning January through May flowering guilds; 126 verified species-year observations in [preston_phenology_1865_1873.csv](data/preston_phenology_1865_1873.csv)) and correlating each species' first-flowering day-of-year (DOY) against our visually digitized **1865–1873 Marlborough College seasonal temperatures** (*Adopted Mean*) provides a striking **biological cross-validation** of the Victorian instrumental archive:

![Victorian Ecological Validation: Rev. T. A. Preston's Marlborough College Phenology Tables (1865–1873)](charts/fig6_preston_phenology_1865_1873.png)

| Species (Preston Table #) | Flowering Guild | 9-Yr Mean Date (DOY) | Interannual Range | Matched Temp Window | Thermal Sensitivity (days / +1°C) | Pearson *r* (*t*, df = 7) |
| :--- | :--- | :--- | ---: | :---: | ---: | ---: |
| **Snowdrop** (*Galanthus nivalis*, #110) | Early spring | 2 Feb (32.8) | 40 d *(11 Jan–20 Feb)* | Jan–Feb | **`−7.08 d/°C`** | **`−0.852`** *(−4.30, p = 0.004)* |
| **Hazel** (*Corylus avellana*, #101) | Early spring | 10 Feb (41.0) | 52 d *(17 Jan–10 Mar)* | Jan–Feb | `−6.64 d/°C` | `−0.620` *(−2.09)* |
| **Lesser Celandine** (*Ranunculus ficaria*, #3) | Early spring | 16 Feb (47.2) | 35 d *(30 Jan–6 Mar)* | Jan–Feb | **`−6.75 d/°C`** | **`−0.909`** *(−5.76, p = 0.0007)* |
| **Daffodil** (*Narcissus pseudonarcissus*, #109) | Mid spring | 6 Mar (65.3) | 50 d *(12 Feb–3 Apr)* | Jan–Mar | **`−9.21 d/°C`** | **`−0.743`** *(−2.93, p = 0.022)* |
| **Wood Anemone** (*Anemone nemorosa*, #1) | Mid spring | 12 Mar (71.2) | 38 d *(27 Feb–6 Apr)* | Jan–Mar | **`−7.91 d/°C`** | **`−0.851`** *(−4.28, p = 0.004)* |
| **Marsh Marigold** (*Caltha palustris*, #7) | Mid spring | 14 Mar (73.4) | 58 d *(14 Feb–13 Apr)* | Jan–Mar | `−8.41 d/°C` | `−0.576` *(−1.87)* |
| **Cowslip** (*Primula veris*, #93) | Mid spring | 29 Mar (88.7) | 18 d *(19 Mar–7 Apr)* | Feb–Apr | `−3.64 d/°C` | `−0.516` *(−1.59)* |
| **Blackthorn / Sloe** (*Prunus spinosa*, #41) | Mid spring | 31 Mar (90.8) | 55 d *(20 Feb–16 Apr)* | Feb–Apr | `−9.11 d/°C` | `−0.549` *(−1.74)* |
| **Cuckoo-flower** (*Cardamine pratensis*, #13) | Mid spring | 5 Apr (97.0) | 40 d *(12 Mar–22 Apr)* | Feb–Apr | **`−10.24 d/°C`** | **`−0.759`** *(−3.08, p = 0.018)* |
| **Bluebell** (*Hyacinthoides non-scripta*, #111) | Mid spring | 12 Apr (101.9) | 21 d *(31 Mar–22 Apr)* | Feb–Apr | **`−5.00 d/°C`** | **`−0.787`** *(−3.38, p = 0.012)* |
| **Horse Chestnut** (*Aesculus hippocastanum*, #26) | Late spring | 1 May (121.3) | 17 d *(25 Apr–12 May)* | Mar–May | `−1.08 d/°C` | `−0.120` *(−0.32)* |
| **Field Maple** (*Acer campestre*, #25) | Late spring | 4 May (124.3) | 23 d *(22 Apr–15 May)* | Mar–May | `−1.88 d/°C` | `−0.141` *(−0.38)* |
| **Hawthorn** (*Crataegus monogyna*, #50) | Late spring | 8 May (127.9) | 14 d *(30 Apr–14 May)* | Mar–May | `−2.72 d/°C` | `−0.375` *(−1.07)* |
| **Dog Rose** (*Rosa canina*, #49) | Late spring | 30 May (150.7) | 22 d *(22 May–13 Jun)* | Mar–May | `−7.65 d/°C` | `−0.646` *(−2.24)* |
| **10-Species Early/Mid-Spring Composite** | **Jan–Apr flora** | **11 Mar (70.9)** | **36 d *(1869 vs. 1865)*** | **Jan–Mar** | **`−7.07 d/°C`** | **`−0.834`** *(−4.00, p = 0.0052)* |

Three biological conclusions stand out clearly from Preston's 1865–1873 tables:
- **Every single species displays a negative thermal slope** (warmer spring → earlier flowering), led by **Lesser Celandine ($r = −0.909$, $p = 0.0007$)**, **Snowdrop ($r = −0.852$)**, **Wood Anemone ($r = −0.851$)**, **Bluebell ($r = −0.787$)**, **Cuckoo-flower ($r = −0.759$)**, and **Daffodil ($r = −0.743$)**. Across the 10-species early/mid-spring composite, the mild late winters of **1869** (`JFM 4.78°C` → composite DOY `53.6 / 23 Feb`) and **1872** (`5.80°C` → DOY `58.5 / 27 Feb`) triggered flowering **31–36 days earlier** than frigid **1865** (`1.59°C` → DOY `89.6 / 31 Mar`).
- **Clear ecological contrast between guilds:** Early- and mid-spring woodland herbs and geophytes exhibit large interannual plasticity (35–58 days) and steep thermal sensitivity (`−5` to `−10 days/°C`), whereas late-spring woody trees (**Horse Chestnut**, **Field Maple**, **Hawthorn**) cluster within narrow 14–23 day windows (`−1.1` to `−2.7 days/°C`), reflecting stronger photoperiodic control and spring thermal buffering.

---

## 5. Marlborough's Climate, 1865–2025

The master series joins the verified College, Met Office and WANHM records (1865–1993) to **Met Office HadUK-Grid, adjusted to Marlborough College** for 1994–2025. It has **138 of 161 years with a complete temperature record and 157 of 161 with complete rainfall**. Years without a complete record (1870, 1886–1888, 1891, 1894–1904, 1924, 1945, 1951, 1962–1964 and 1989 for temperature; 1962–1964 and 1989 for rainfall) are left empty, not filled.

![Marlborough annual temperature and rainfall, 1865–2025](charts/fig5_marlborough_1865_2025.png)

### 5.1 Joining HadUK-Grid to the College record

HadUK-Grid (v1.3.2.ceda) interpolates UK station observations onto a 1 km grid. The monthly series for the grid cell containing the College (51.416 N, 1.735 W) was extracted for 1961–2025. Over the 1961–1993 overlap:

| | Months | College minus grid | Monthly correlation | 1961–1983 | 1984–1993 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Maximum temperature | 384 | +0.03 °C | 0.999 | −0.01 °C | +0.11 °C |
| Minimum temperature | 384 | −0.01 °C | 0.996 | −0.03 °C | +0.04 °C |
| Rainfall (24 complete years) | 368 | ×1.005 | 0.985 (annual 0.998) | | |

The full-overlap offsets are applied from 1994. Back-applied to 1961–1993 they reproduce the College's annual mean temperature to within 0.08 °C and annual rainfall to within 2 mm on average. Two cautions: HadUK-Grid used the College's own observations until the station closed, so close agreement is expected and is not an independent test; and the College ran about 0.1 °C warmer in maximum temperature against the grid after 1984, in line with the site change discussed in Section 3.5. Using the 1961–1983 offsets instead would lower 1994–2025 by about 0.03 °C. From 1994 the values are the 1 km grid cell, not readings from a College thermometer. A later audit (28 December 2026) found the 1993/94 join clean against HadCET (−0.04 °C over 10 complete years either side) and confirmed the internal College steps in 1984 and 1990–93; flowering dates independently support spring warming of the order of 1–2 °C. See [MODERN_DATA_AUDIT.md](MODERN_DATA_AUDIT.md).

### 5.2 Trends

Straight-line (least-squares) trends through the annual values, with a 95% range widened for year-to-year persistence:

| Period | Marlborough temperature | Central England Temperature | Marlborough rainfall |
| :--- | ---: | ---: | ---: |
| 1865–2025 (138 T / 157 R years) | **+0.10 °C/decade** (+0.07 to +0.12) | +0.09 (+0.06 to +0.11) | −0.7 mm/decade (−5.6 to +4.3) |
| 1921–2025 (98 / 101 years) | **+0.14 °C/decade** (+0.09 to +0.19) | +0.12 (+0.07 to +0.17) | −2.9 mm/decade (−11.8 to +6.0) |
| 1961–2025 (61 / 61 years) | **+0.31 °C/decade** (+0.23 to +0.38) | +0.27 (+0.20 to +0.34) | +12.7 mm/decade (−5.9 to +31.2) |

In plain terms: Marlborough has warmed by about 1.5 °C since the 1860s, closely following Central England, and the warming since 1961 is three times the long-term rate. None of the rainfall trends can be told apart from zero. Using the alternative site-adjusted College temperatures (pre-1984 datum) changes the temperature trends by less than 0.01 °C per decade.

![How fast Marlborough has warmed, from three starting points](charts/fig8_marlborough_warming_rates.png)

**Other ways to describe the shape.** A single straight line is a summary, not a description. The same 138 annual means were also fitted with a smooth curve, a step-change model, a one-bend hinge and a regression on ln(CO2) (see [METHODS.md](METHODS.md) section 10 and [fig9](charts/fig9_marlborough_trend_views.png)). The step model (minimum 15 years per segment, breaks chosen by BIC) places breakpoints at 1920, 1990 and 2011, with segment means of 8.72, 9.03, 9.82 and 10.35 °C; Central England at the same years gives breaks at 1933 and 1997. The hinge bends at 1985 (90% range 1970–1995), from +0.04 to +0.38 °C per decade; Central England bends at 1986. Temperature against ln(CO2) gives R² = 0.52 (Central England 0.43). All four fit about equally well, and step models and a smooth CO2-driven rise can fit similar data, so the shape does not by itself show a cause. The College record also has a maximum-temperature step near 1990 (section 3.5) that Central England lacks, which affects the step and hinge fits.

### 5.3 Thirty-year averages

| Period | Marlborough temperature (years) | Central England | Period | Marlborough rainfall (years) |
| :--- | ---: | ---: | :--- | ---: |
| 1865–1885 | 8.75 °C (20) | 9.25 °C | 1881–1910 | 770 mm (30) |
| 1921–1950 | 9.07 °C (28) | 9.57 °C | 1921–1950 | 848 mm (30) |
| 1961–1990 | 9.00 °C (26) | 9.46 °C | 1961–1990 | 784 mm (26) |
| 1991–2020 | 9.93 °C (30) | 10.27 °C | 1991–2020 | 823 mm (30) |

**Extremes, 1865–2025:**
- **Warmest years:** 2022 and 2025 (10.91 °C), 2023 (10.84 °C), 2014 (10.68 °C), 2020 and 2024 (10.65 °C).
- **Coldest years:** 1879 (7.33 °C), 1892 (7.69 °C), 1909 (8.00 °C), 1917 (8.06 °C).
- **Wettest years:** 1903 (1,130 mm), 1927 (1,126 mm), 1882 (1,112 mm), 1960 (1,110 mm), 2023 (1,108 mm).
- **Driest years:** 1921 (465 mm), 1996 (523 mm), 1870 (598 mm), 1887 (603 mm).

Two points stand out when the 1954–1978 WANHM reports are seen in this 160-year frame:
1. **The WANHM years sit on a flat mid-century plateau.** The 30-year average barely moved between 1921–1950 and 1961–1990, so neither Jennings nor Rogers would have seen a warming trend. The rise came afterwards.
2. **WANHM captured a dry spell, not a new normal.** 1966–1978 averaged 785 mm, below both the Victorian and the early twentieth-century averages, and recent wet years are matched by wet years in 1882, 1903, 1927 and 1960.

### 5.4 Note on Co-Published WANHM Natural History Series (1954–1978)

An audit of the co-published Natural History Section reports across Vols. 56–74 indicates that they serve best as **qualitative contextual corroboration** rather than parallel quantitative phenology series: *Wiltshire Plant Notes* consist almost exclusively of locality and parish checklists; *Wiltshire Bird Notes* dropped routine migration-date tables in 1956 (though their introductory reviews vividly corroborate cold-winter mortality and storm-driven vagrants in 1956, 1963, and 1974); and B. W. Weddell's *Entomological Reports* regularly open with pithy seasonal weather-impact summaries (e.g. 1963: *"Truly a season to write off! I saw my one and only Red Admiral on 30th September, and never a Painted Lady at all"*). For systematic quantitative phenology in Wiltshire, Preston's 1865–1873 MCNHS tables remain unmatched.

---

## References & Archival Sources

1. **Jennings, R. A. U. (1955–1966):** *The Weather of 1954* through *The Weather of 1965*, *The Wiltshire Archaeological and Natural History Magazine* (WANHM), Vols. 56–61. Digitized via Biodiversity Heritage Library / Internet Archive.
2. **Rogers, T. E. (1967–1979):** *The Weather of 1966* through *The Weather of 1978*, *The Wiltshire Archaeological and Natural History Magazine* (WANHM), Vols. 62–74 (with termination note in Vol. 75, 1980).
3. **Preston, Rev. T. A. (1866–1884):** *Report of the Marlborough College Natural History Society* (1865–1883 annual meteorological summaries, 1865–1872 General Summary, 1864–1877 multi-year rainfall/rain-days tables, and *Tables of First Flowering of Plants 1865–1873* in Report No. 18, Christmas 1873, pp. 96–166). Internet Archive / Google Books (`reportmarlborou01unkngoog`, `06socigoog`, `03socigoog`, `00socigoog`).
4. **Met Office (1884–1921):** *Monthly Weather Report of the Meteorological Office*, Years 1884–1885 (Monthly Table II) and Years 1905–1920 (Annual Summary Tables XXVI, B, and III). National Meteorological Library & Archive Digital Repository (`digital.nmla.metoffice.gov.uk`, collection `METDLA/6/1/2`).
5. **Met Office (2026):** *Met Office MIDAS Open: UK Land Surface Stations Data (1853–current)*, `dataset-version-202607`, Centre for Environmental Data Analysis (CEDA). Station `00891_marlborough` (`uk-daily-temperature-obs` & `uk-daily-rain-obs`, `qcv-1`, 1875–1996).
6. **Hawkins, E., Burt, S., McCarthy, M., et al. (2022):** *Millions of historical monthly rainfall observations taken in the UK and Ireland rescued by citizen scientists*. *Geoscience Data Journal*, 10(2), 246–261. (Met Office NMA Ten-Year Sheets for Marlborough College, Station 1530, `SU185686`, and Marlborough–Mildenhall, `RR2874`, `SU209694`, 1864–1960). Where Rainfall Rescue and the Monthly Weather Report differ, we use Rainfall Rescue: it transcribes the Met Office Ten Year Rainfall Sheets, compiled after the Monthly Weather Report and incorporating later corrections, and each value was keyed independently by several volunteers (Hawkins et al. 2022, Geoscience Data Journal, https://doi.org/10.1002/gdj3.107). MWR totals for 1909, 1919 and 1920 differ by up to 0.5 in.
7. **Eric Gilbert, Windrush Weather, Marlborough:** Neighbouring-station overlap used only as an independent check; see the acknowledgement in Section 3.4 (`https://www.windrushweather.co.uk/`).
8. **Parker, D. E., Legg, T. P., and Folland, C. K. (1992):** *A new daily Central England Temperature series, 1772–1991* (Met Office Hadley Centre HadCET, 1659–present) and **Alexander, L. V. & Jones, P. D. (2000):** HadUKP regional precipitation series (`HadEWP`, `HadSEEP`, `HadSWEP`).
9. **NOAA National Centers for Environmental Information (2026):** Global Historical Climatology Network Daily (GHCN-Daily), Station `UKE00102158` (RAF Lyneham, Wiltshire, 1960–2026).
10. **Met Office; Hollis, D.; Carlisle, E.; Kendon, M.; Packman, S.; Doherty, A. (2026):** *HadUK-Grid Gridded Climate Observations on a 1km grid over the UK, v1.3.2.ceda (1836–2025)*. NERC EDS Centre for Environmental Data Analysis. doi:10.5285/789b3065d74a4c948ab05d33556c86d0. Method: **Hollis, D., McCarthy, M., Kendon, M., Legg, T. and Simpson, I. (2019):** HadUK-Grid – A new UK dataset of gridded climate observations, *Geoscience Data Journal*, 6, 151–159. Open Government Licence v3.0.

---

## Appendix: Open Data, Bug Report & Reproducible Code Inventory

All open datasets, visual verification tables, figures, bug report, interactive web explorer, and reproducible Python scripts are stored in this repository:

- **Methods, data dictionary and change log:** [METHODS.md](METHODS.md), [DATA_DICTIONARY.md](DATA_DICTIONARY.md), [CHANGELOG.md](CHANGELOG.md).
- **Master series (`1865–2025`) and trends:** [marlborough_master_1865_2025_annual.csv](data/marlborough_master_1865_2025_annual.csv) (`138/161` temperature years, `157/161` rainfall years), [marlborough_college_1865_1993_annual.csv](data/marlborough_college_1865_1993_annual.csv), [haduk_grid_marlborough_1km_monthly_1961_2025.csv](data/haduk_grid_marlborough_1km_monthly_1961_2025.csv), [haduk_college_overlap_stats.json](data/haduk_college_overlap_stats.json) and [marlborough_trends_summary.json](data/marlborough_trends_summary.json), with the alternative trend views in [marlborough_trend_views.json](data/marlborough_trend_views.json) and [fig9](charts/fig9_marlborough_trend_views.png).
- **Newly Digitized Met Office MWR (`1884–1885` & `1905–1920`):** [mwr_marlborough_1884_1885_monthly.csv](data/mwr_marlborough_1884_1885_monthly.csv) and [mwr_marlborough_1905_1920_annual.csv](data/mwr_marlborough_1905_1920_annual.csv).
- **Victorian Marlborough College NHS (`1865–1883`) & Preston Phenology (`1865–1873`):** [marlborough_college_1865_1883_monthly.csv](data/marlborough_college_1865_1883_monthly.csv), [marlborough_college_1865_1883_annual.csv](data/marlborough_college_1865_1883_annual.csv), [preston_phenology_1865_1873.csv](data/preston_phenology_1865_1873.csv), and [preston_phenology_summary.json](data/preston_phenology_summary.json).
- **WANHM Verified Datasets (`1954–1978`):** [wanham_monthly_anomalies_1954_1978.csv](data/wanham_monthly_anomalies_1954_1978.csv), [wanham_annual_totals_1966_1978.csv](data/wanham_annual_totals_1966_1978.csv), [wanham_monthly_numeric_1976_1978.csv](data/wanham_monthly_numeric_1976_1978.csv), [wanham_prose_extremes_1954_1978.csv](data/wanham_prose_extremes_1954_1978.csv). Year-by-year summaries of all 25 reports, with links to the page scans, are in [wanham_weather_1954_1978_summaries.md](articles/wanham_weather_1954_1978_summaries.md); the full report texts are not republished.
- **Formal CEDA / Met Office MIDAS Bug Report:** [CEDA_MIDAS_00891_Marlborough_Bug_Report.md](CEDA_MIDAS_00891_Marlborough_Bug_Report.md).
- **Interactive Web & Blog Edition:** [marlborough_160yr_climate_explorer.html](docs/index.html), published at [https://timdaw37.github.io/marlborough-weather/](https://timdaw37.github.io/marlborough-weather/). Repository: [https://github.com/TimDaw37/marlborough-weather](https://github.com/TimDaw37/marlborough-weather).
- **Six-Station Rural Neighbour & UHI Audit (`1921–1996`):** [midas_marlborough_rural_neighbour_annual.csv](data/midas_marlborough_rural_neighbour_annual.csv), [midas_marlborough_fixed_effects_rural_1921_1996.csv](data/midas_marlborough_fixed_effects_rural_1921_1996.csv), and [midas_rural_neighbours_audit.json](data/midas_rural_neighbours_audit.json).
- **Publication Figures (`charts/`):** `fig1_wanham_monthly_heatmap_1954_1978.png`, `fig2_wanham_validation_calibration.png`, `fig5_marlborough_1865_2025.png`, `fig6_preston_phenology_1865_1873.png`, `fig7_rural_uhi_homogenization_1921_1996.png`, `fig8_marlborough_warming_rates.png`, `fig9_marlborough_trend_views.png`.
