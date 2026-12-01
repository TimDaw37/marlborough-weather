# Survey & Digitization of *Report of the Marlborough College Natural History Society* on Internet Archive

> **Digitization Complete (1865–1883):** All 19 annual 90°-rotated meteorological summary tables (**1865–1883**, 228 monthly rows × 21+ variables) plus the 1865–1872 8-year General Summary and 1864–1877 multi-year rainfall cross-check tables have now been rotated upright, visually transcribed, arithmetically validated (`0` hard errors; `0` mismatches across 338 rainfall/rain-day cross-check entries), and externally validated against Met Office HadCET (monthly $r = 0.9944$, Glaisher-reduced offset `−0.543°C`) and HadEWP (monthly $r = 0.8923$). Outputs: [`data/marlborough_college_1865_1883_monthly.csv`](data/marlborough_college_1865_1883_monthly.csv), [`data/marlborough_college_1865_1883_annual.csv`](data/marlborough_college_1865_1883_annual.csv), [`data/marlborough_college_1865_1883.json`](data/marlborough_college_1865_1883.json), and [`data/marlborough_college_1865_1883_validation.json`](data/marlborough_college_1865_1883_validation.json).

## Executive Summary

All hard numerical measurements published in the *Wiltshire Archaeological and Natural History Magazine* (WANHM) weather reports (1954–1978) come from the **Marlborough College meteorological station** (continuous records from **1865**, sunshine from **1882**). At the close of his 1965 report, R. A. U. Jennings pointed readers to the *Report of the Marlborough College Natural History Society*—specifically noting a **centenary summary (1865–1964)** in the 1964 report.

An audit of all **11 digitized volumes** of *Report of the Marlborough College Natural History Society* on the Internet Archive (`reportmarlborou*`) reveals two critical findings:

1. **Severe Archive.org metadata mislabeling (1865–1883, NOT 1896–1965):** Although Internet Archive's `volume` metadata fields claim these scans cover `nos. 45–105 (1896–1965)`—including a volume supposedly holding `1957–1965`—**every single one of the 11 scans is actually from the early Victorian run (1865–1883)**. Google Books originally digitized only the pre-1884 public-domain volumes for this deposit, and the catalog volume labels were misaligned during import.
2. **Rich hidden instrumental tables (1865–1883) obscured by 90° page rotation:** The volumes contain detailed **landscape-printed instrumental meteorological tables** (verified visually on `reportmarlborou04socigoog`, p. 219) plus monthly narrative summaries (*Summary of the Weather for 1876, 1877, 1880, 1881*, etc.) and 9-year phenology-vs-weather correlation tables (1865–1874). Because the instrumental tables are rotated 90° on the page, Google Books OCR reads across columns vertically and turns them into gibberish—making them invisible to keyword search even though the scanned tables themselves are crisp and readable.

---

## Verified Inventory of Internet Archive Volumes (Actual vs. Mislabeled)

| Actual Period Covered | IA Identifier | Mislabeled IA `volume` Field | Pages | Notable Weather / Meteorological Content |
|---|---|---|---|---|
| **1865–1866** (Midsummer 1865 – Christmas 1866) | [`reportmarlborou04socigoog`](https://archive.org/details/reportmarlborou04socigoog) | `no. 49; no. 1900` | 309 | Side-by-side 1865 vs. 1866 monthly landscape instrumental tables (12 variables; verified visually) + monthly barometer/wind notes |
| **1865–1866** *(duplicate scan)* | [`reportmarlborou02socigoog`](https://archive.org/details/reportmarlborou02socigoog) | *(blank)* | 309 | Same 1865–1866 reports as `04socigoog` |
| **1866–1868** (Christmas 1866 – Midsummer 1868) | [`reportmarlborou00unkngoog`](https://archive.org/details/reportmarlborou00unkngoog) | *(blank)* | 453 | Monthly weather remarks + rotated instrumental meteorological tables |
| **1866–1868** *(overlapping scan)* | [`reportmarlborou07socigoog`](https://archive.org/details/reportmarlborou07socigoog) | `nos. 70-74; nos. 1921-1925` | 357 | Overlaps 1866–1868 reports |
| **1865–1870** (incl. Midsummer 1869 – Midsummer 1870) | [`reportmarlborou01socigoog`](https://archive.org/details/reportmarlborou01socigoog) | `nos. 75-80; nos. 1926-1931` | 517 | Early half-yearly reports through Midsummer 1870 + meteorological tables |
| **1869–1870** *(overlapping scan)* | [`reportmarlborou02unkngoog`](https://archive.org/details/reportmarlborou02unkngoog) | `()no. 45-47, 1896-98` | 445 | Midsummer 1869 – Midsummer 1870 |
| **1871–1872** (Midsummer 1871 – Christmas 1872) | [`reportmarlborou05socigoog`](https://archive.org/details/reportmarlborou05socigoog) | `nos. 81-86; nos. 1932-1937` | 523 | Half-yearly reports for 1871–1872 |
| **1873–1874** (Midsummer 1873 – Christmas 1874; 17th–20th Reports) | [`reportmarlborou01unkngoog`](https://archive.org/details/reportmarlborou01unkngoog) | `()no. 87-95, 1938-46` | 572 | Extensive 9-year (1865–1873/74) phenology + weather tables (mean temp, mean daily rainfall, rainy days vs. first flowering dates) |
| **1875–1876** (Midsummer 1875 – Christmas 1876) | [`reportmarlborou06socigoog`](https://archive.org/details/reportmarlborou06socigoog) | `nos. 60-62; nos. 1911-1913` | 651 | *Summary of the Weather for 1876* (month-by-month prose with exact barometer, max/min/mean temp, rainfall, snow dates, wind) + tables |
| **1877–1879** (Midsummer 1877 – Christmas 1879) | [`reportmarlborou03socigoog`](https://archive.org/details/reportmarlborou03socigoog) | `nos. 63-69; nos. 1914-1920` | 567 | *Summary of the Weather for 1877* + 1878–1879 annual reports |
| **1880–1883** (Christmas 1880 – Christmas 1883) | [`reportmarlborou00socigoog`](https://archive.org/details/reportmarlborou00socigoog) | `nos. 98-105; nos. 1957-1965` | 815 | *Summary of the Weather for 1880* & *1881* (incl. Jan 18, 1881 blizzard) + 1882–1883 annual reports |

*(One additional IA entry, `paper-doi-10_1038_009120c0`, is a 2-page 1873 Nature review of the 17th Half-Yearly Report.)*

---

## Variables Found in the Marlborough College Instrumental Tables (1865–1883)

Visual inspection of the rotated meteorological table in `reportmarlborou04socigoog` (leaf `n0219`, comparing **Jan–June 1866 vs. Jan–June 1865**) shows **12 monthly instrumental columns**—far richer than the 1954–1975 WANHM summaries:

1. **Mean height of Barometer** (inches, to 0.001 in)
2. **Monthly barometric range** (inches, to 0.001 in)
3. **Mean temperature of air** (°F, to 0.1°F)
4. **Mean daily temperature range** (°F)
5. **Maximum in shade** (°F)
6. **Minimum in shade** (°F)
7. **Maximum in sun** (°F — solar radiation thermometer)
8. **Minimum on grass** (°F)
9. **Mean degree of humidity** (%)
10. **Mean amount of cloud** (0–10 scale)
11. **Amount of rain** (inches, to 0.001 in)
12. **Number of days on which rain fell**

By the late 1870s (`reportmarlborou06socigoog`, `03socigoog`, `00socigoog`), the annual *Summary of the Weather* adds month-by-month prose citing barometric extremes reduced to 32°F/sea level, cold/warm spells, snow dates, and wind direction alongside the tabular appendices.

---

## Where to Get the 1884–1965 Pre-WANHM / Full Marlborough Numerical Series

Because Archive.org's *Marlborough College NHS* scans stop at **1883**, the **1884–1965** numerical series (including the **1964 centenary summary**) must be sourced elsewhere:

1. **Met Office MIDAS Open via CEDA Archive** (`https://archive.ceda.ac.uk/`): The official digitized UK Land Surface Stations archive includes **Marlborough** station records starting from **1864/1865** (daily rainfall `DLY3208`, daily max/min temperatures, and climatological observations), freely downloadable as structured CSV without OCR errors.
2. **HathiTrust Digital Library**: Holds a wider digitized run of *Report of the Marlborough College Natural History Society* (pre-1929 volumes are generally full-view in the US; post-1929 volumes—including the 1954–1965 reports—are search-only due to copyright).
3. **Met Office National Meteorological Library & Archive (NMLA)** and **Marlborough College Archives**: Hold the original Rev. T. A. Preston weather diaries (1864 onward) and the complete physical print run of the *Report of the Marlborough College Natural History Society*, including the **1964 Report (No. 104)** containing the 1865–1964 centenary summary.
