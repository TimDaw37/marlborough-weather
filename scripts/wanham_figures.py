"""Pull the numeric figures quoted in the text of the WANHM weather reports.

Used by build_datasets.py and refresh_wanham_figures.py to fill the temp_mentions, rain_mentions and sun_mentions columns of
data/wanham_prose_extremes_1954_1978.csv. Only numbers with a unit are kept; no report wording is stored.

The 1950s-70s print was read from scans, and the OCR turns the decimal point into many things (a hyphen, a degree sign, a colon, a
middle dot, or nothing at all). The rules are therefore strict, and a figure that cannot be read reliably is dropped, not guessed:

* A four-digit number with no decimal part and a year-like value is a year, not a measurement.
* A decimal separator may be '.', a middle dot, ':', a degree sign directly before a digit ("23\u00b07"), or a hyphen.
  A hyphen is a decimal point only where the digits make that clear for the unit (for example "5-50 inches", "53-5 \u00b0F",
  "72-8 hours", "161-8 mm", or "0-2" with a leading zero). Otherwise ("2-4 inches") it is a range and the figure is dropped.
* A minus sign counts only when it is attached to the number and not preceded by a letter or digit (so a range hyphen never makes a
  negative temperature). A leading dash is ignored for rainfall, sunshine and lengths.
* Every figure must lie inside plausible bounds for the unit.
* Where the text gives both units, the pair must agree (\u00b0C with \u00b0F, mm with inches). A pair that disagrees is dropped. A
  three-digit Celsius or millimetre figure that is out of bounds is repaired (decimal point restored) only when the paired figure
  confirms it.
* Snow depths (cm, or "of snow") are not rainfall and are left out.

Run `python scripts/wanham_figures.py --selftest` to check the rules on made-up sentences.
"""
import re

MINUS = "\u2212"
_NEG_CHARS = "\u2014\u2013\u2212-"

_INT = r"(?:\d{1,3}(?:,\d{3})+|\d{1,4})"
_NUM = (
    r"(?P<neg>(?<![\w.])[" + _NEG_CHARS + r"])?"
    r"(?P<int>" + _INT + r")"
    r"(?:(?P<sep>[.\u00b7:\u00b0\-])(?P<frac>\d{1,3})(?!\d))?"
)
_UNIT = (
    r"(?P<unit>\s*(?:"
    r"\u00b0\s*(?P<cf1>[CF])\b"
    r"|deg(?:rees|\.)?\s*(?P<cf2>[CF])\b"
    r"|(?P<mm>mm)\b"
    r"|(?P<ins>ins|inch(?:es)?)\b"
    r"|(?P<cm>cms?)\b"
    r"|(?P<hrs>hrs?|hours?)\b"
    r"))"
)
TOKEN = re.compile(_NUM + _UNIT, re.I)

BOUNDS = {"C": (-25.0, 40.0), "F": (-13.0, 104.0), "mm": (0.0, 1500.0), "in": (0.0, 60.0), "hours": (0.0, 2500.0)}


def normalise(text):
    """Join words split by a line-break hyphen, fix known OCR slips, collapse whitespace."""
    t = re.sub(r"([A-Za-z])-\s+([a-z])", r"\1\2", text)
    t = re.sub(r"(\d)\.l(?=ins\b)", r"\g<1>.1", t)  # '4.lins' is 4.1 ins
    return re.sub(r"\s+", " ", t)


def _dash_is_decimal(left, right, unit):
    if left == "0":
        return True
    if unit == "in":
        return len(left) <= 2 and len(right) == 2
    if unit in ("hours", "mm"):
        return len(left) >= 2 and len(right) == 1
    if unit in ("C", "F"):
        return len(left) <= 2 and len(right) == 1
    return False


def _tokens(text):
    """Yield dicts for each candidate figure, in order, with a 'reject' reason when it cannot be used."""
    for m in TOKEN.finditer(text):
        g = m.groupdict()
        if g["cf1"] or g["cf2"]:
            unit = (g["cf1"] or g["cf2"]).upper()
        elif g["mm"]:
            unit = "mm"
        elif g["ins"]:
            unit = "in"
        elif g["cm"]:
            unit = "cm"
        else:
            unit = "hours"
        left = g["int"].replace(",", "")
        sep, frac = g["sep"], g["frac"]
        tok = {"raw": m.group(0).strip(), "unit": unit, "start": m.start(), "end": m.end(), "reject": None, "value": None, "dp": 0}
        if unit == "cm":
            tok["reject"] = "snow depth (cm), not rainfall"
            yield tok
            continue
        if re.match(r"\s*(?:\(?\s*)?of snow\b", text[m.end():m.end() + 14], re.I):
            tok["reject"] = "snow depth"
            yield tok
            continue
        if sep is None and len(left) == 4 and 1500 <= int(left) <= 2100:
            tok["reject"] = "year, not a measurement"
            yield tok
            continue
        if sep == "-" and not _dash_is_decimal(left, frac, unit):
            tok["reject"] = "range hyphen, not a decimal point"
            yield tok
            continue
        s = left + ("." + frac if sep else "")
        v = float(s)
        if g["neg"] and unit in ("C", "F"):
            v = -v
        tok["value"], tok["dp"] = v, (len(frac) if sep else 0)
        yield tok


def _fmt(v, dp):
    s = f"{abs(v):.{dp}f}"
    return (MINUS if v < 0 else "") + s


def _pair_next(toks, i, want, gap=14):
    """The next token of unit `want` that starts within `gap` characters after token i ends."""
    t = toks[i]
    for j in range(i + 1, len(toks)):
        u = toks[j]
        if u["start"] - t["end"] > gap:
            return None
        if u["unit"] == want and u["reject"] is None:
            return j
    return None


def extract_figures(text):
    """Return (figures, rejected). figures = dict(temps, rains, suns) of unique formatted strings in text order.
    rejected = list of (raw, reason) for figures that were looked at and dropped."""
    text = normalise(text)
    toks = list(_tokens(text))
    for i, t in enumerate(toks):  # bounds and unit pairs
        if t["reject"] or t["value"] is None:
            continue
        lo, hi = BOUNDS[t["unit"]]
        if not lo <= t["value"] <= hi:
            t["out_of_bounds"] = True
    for i, t in enumerate(toks):  # cross-check C with F and mm with inches
        if t["reject"]:
            continue
        pairs = (("C", "F", lambda c: c * 9 / 5 + 32, 0.7), ("mm", "in", lambda mm: mm / 25.4, None))
        for a, b, conv, tol in pairs:
            if t["unit"] != a:
                continue
            j = _pair_next(toks, i, b)
            if j is None:
                continue
            u = toks[j]
            tolerance = tol if tol is not None else max(0.06, 0.5 * 10 ** (-u["dp"]) + 0.01)
            if abs(conv(t["value"]) - u["value"]) <= tolerance and not t.get("out_of_bounds"):
                t["paired_ok"], u["paired_ok"] = True, True
                continue
            # a dropped decimal point: 248 for 24.8, 3 digits only, and only if the paired figure confirms it
            fixed = t["value"] / 10.0
            if t.get("out_of_bounds") and 100 <= abs(t["value"]) < 1000 and t["dp"] == 0 and abs(conv(fixed) - u["value"]) <= tolerance:
                t["value"], t["dp"], t["repaired"] = fixed, 1, True
                t.pop("out_of_bounds", None)
                t["paired_ok"], u["paired_ok"] = True, True
            else:
                t["reject"], u["reject"] = "pair of units disagrees", "pair of units disagrees"
    out = {"temps": [], "rains": [], "suns": []}
    rejected = []
    seen = set()
    for t in toks:
        if t["reject"] is None and t.get("out_of_bounds"):
            t["reject"] = "outside plausible range"
        if t["reject"]:
            rejected.append((t["raw"], t["reject"]))
            continue
        v, dp, u = t["value"], t["dp"], t["unit"]
        if u in ("C", "F"):
            key, label = "temps", _fmt(v, dp) + "\u00b0" + u
        elif u == "mm":
            key, label = "rains", _fmt(v, dp) + " mm"
        elif u == "in":
            key, label = "rains", _fmt(v, dp) + " inches"
        else:
            key, label = "suns", _fmt(v, dp) + " hours"
        if label not in seen:
            seen.add(label)
            out[key].append(label)
    return out, rejected


def _selftest():
    cases = [
        # (made-up sentence, temps, rains, suns)
        ("A rainfall of 4-91 inches fell.", [], ["4.91 inches"], []),
        ("It was 23\u00b07\u00b0 F, near the record of 53-5 \u00b0F.", ["23.7\u00b0F", "53.5\u00b0F"], [], []),
        ("Falls of from 2-4 inches were reported.", [], [], []),
        ("Rain fell in 1963 in the north and 1971 in Wiltshire.", [], [], []),
        ("Reaching 248\u00b0C (76-6\u00b0F) on the day.", ["24.8\u00b0C", "76.6\u00b0F"], [], []),
        ("A drop below \u20144\u00b0C (25\u00b0F), then 12 mm. (0-47 ins.).", ["\u22124\u00b0C", "25\u00b0F"], ["12 mm", "0.47 inches"], []),
        ("About 20 cms. of snow and 7 inches of snow fell.", [], [], []),
        ("With 191-7 hrs. of sun and 72-8 hours later.", [], [], ["191.7 hours", "72.8 hours"]),
        ("A value of 300\u00b0C (50\u00b0F) cannot be right.", [], [], []),
        ("March-July gave 6.9 degrees C (44.4degrees F).", ["6.9\u00b0C", "44.4\u00b0F"], [], []),
        ("Only 4.lins. fell, 104mm in all.", [], ["4.1 inches", "104 mm"], []),
    ]
    bad = 0
    for text, temps, rains, suns in cases:
        got, _ = extract_figures(text)
        ok = got["temps"] == temps and got["rains"] == rains and got["suns"] == suns
        if not ok:
            bad += 1
            print("FAIL:", text, "->", got)
    print(f"selftest: {len(cases) - bad} of {len(cases)} cases pass")
    return bad == 0


if __name__ == "__main__":
    import sys
    sys.exit(0 if _selftest() else 1)
