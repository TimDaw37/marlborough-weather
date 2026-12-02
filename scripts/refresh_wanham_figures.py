"""Re-read the numeric figures quoted in the WANHM reports and update data/wanham_prose_extremes_1954_1978.csv.

Needs the local verbatim transcription articles/wanham_weather_reports_1954_1978.md, which is not published (copyright), so this
script only runs where that file exists. It rewrites the temp_mentions, rain_mentions and sun_mentions columns using
wanham_figures.extract_figures and leaves every other column alone. Without --write it only prints the before/after list.

Usage: python scripts/refresh_wanham_figures.py [--write]
"""
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wanham_figures import extract_figures  # noqa: E402

BASE = os.path.dirname(HERE)
SRC = os.path.join(BASE, "articles", "wanham_weather_reports_1954_1978.md")
CSV_FP = os.path.join(BASE, "data", "wanham_prose_extremes_1954_1978.csv")


def narratives(path):
    t = open(path, encoding="utf-8").read()
    secs = list(re.finditer(r"^## The Weather (?:of|for) (\d{4}) .*$", t, re.M))
    out = {}
    for i, m in enumerate(secs):
        end = secs[i + 1].start() if i + 1 < len(secs) else len(t)
        body = t[m.end():end]
        h = re.search(r"^### ", body, re.M)
        out[int(m.group(1))] = body[:h.start()] if h else body
    return out


def main():
    if not os.path.isfile(SRC):
        sys.exit("The local transcription is not present, so the figures cannot be re-read. The published CSV is unchanged.")
    narr = narratives(SRC)
    rows = list(csv.DictReader(open(CSV_FP, newline="", encoding="utf-8")))
    fields = list(rows[0].keys())
    for r in rows:
        yr = int(r["year"])
        fig, rej = extract_figures(narr[yr])
        new = {"temp_mentions": " ; ".join(fig["temps"]), "rain_mentions": " ; ".join(fig["rains"]), "sun_mentions": " ; ".join(fig["suns"])}
        changed = any(r[k] != v for k, v in new.items())
        print(f"{yr}{' *' if changed else ''}")
        for k, v in new.items():
            print(f"   {k:14s} before: {r[k] or '-'}\n   {'':14s} after:  {v or '-'}")
        if rej:
            print("   dropped:", "; ".join(f"{a!r} ({b})" for a, b in rej))
        r.update(new)
    if "--write" in sys.argv:
        with open(CSV_FP, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
        print("written", CSV_FP)


if __name__ == "__main__":
    main()
