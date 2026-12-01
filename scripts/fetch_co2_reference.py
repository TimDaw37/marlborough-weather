#!/usr/bin/env python3
"""
Fetch annual atmospheric CO2 for 1865 to the latest full year and write data/reference/co2_annual_1865_2025.csv.

  1959 onward : NOAA Global Monitoring Laboratory, Mauna Loa annual mean
                https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_annmean_mlo.txt
                (NOAA data, free to use with citation: Keeling et al. / Lan et al., NOAA GML)
  1865-1958   : Law Dome ice-core spline, MacFarling Meure et al. (2006), Geophys. Res. Lett. 33, L14810,
                via NOAA NCEI Paleoclimatology (public data)
                https://www.ncei.noaa.gov/pub/data/paleo/icecore/antarctica/law/law2006.txt
The two records join at 1958/1959 with a step of about 1 ppm; Law Dome is an ice-core record smoothed to
roughly decadal resolution, so year-to-year detail before 1959 is not real signal.
Usage: python scripts/fetch_co2_reference.py
"""
import csv, os, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "reference", "co2_annual_1865_2025.csv")
MLO = "https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_annmean_mlo.txt"
LAW = "https://www.ncei.noaa.gov/pub/data/paleo/icecore/antarctica/law/law2006.txt"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (marlborough-weather)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", errors="replace")


mlo = {}
for ln in get(MLO).splitlines():
    p = ln.split()
    if len(p) >= 2 and not ln.startswith("#") and p[0].isdigit():
        mlo[int(p[0])] = float(p[1])

# Law Dome multi-gas spline table: ten columns per row, CH4 (year, value, growth, ...), CO2 (year, value, growth), N2O (...).
# CO2 year and value are columns 5 and 6. Keep whole-year rows.
law = {}
for ln in get(LAW).splitlines():
    p = ln.split()
    if len(p) == 10:
        try:
            yr, val = float(p[4]), float(p[5])
        except ValueError:
            continue
        if 1850 <= yr <= 1965 and 260 <= val <= 330 and abs(yr - round(yr)) < 1e-6:
            law[int(round(yr))] = val
if 1865 not in law or 1958 not in law:
    raise SystemExit("Law Dome table did not parse as expected; check the source format.")

rows = []
for y in range(1865, max(mlo) + 1):
    if y >= 1959 and y in mlo:
        rows.append((y, round(mlo[y], 2), "NOAA GML Mauna Loa annual mean"))
    elif y in law:
        rows.append((y, round(law[y], 2), "Law Dome spline (MacFarling Meure et al. 2006, via NOAA NCEI)"))
    else:
        lo = max(k for k in law if k < y); hi = min(k for k in law if k > y)
        rows.append((y, round(law[lo] + (y - lo) / (hi - lo) * (law[hi] - law[lo]), 2), "Law Dome spline, linearly interpolated"))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["year", "co2_ppm", "source"])
    w.writerows(rows)
print("wrote", OUT, len(rows), "rows;", rows[0], rows[-1])
