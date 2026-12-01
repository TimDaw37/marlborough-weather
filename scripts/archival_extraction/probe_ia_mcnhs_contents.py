import urllib.request, json, re

idents = [
    'reportmarlborou00socigoog',
    'reportmarlborou01socigoog',
    'reportmarlborou02socigoog',
    'reportmarlborou03socigoog',
    'reportmarlborou04socigoog',
    'reportmarlborou05socigoog',
    'reportmarlborou06socigoog',
    'reportmarlborou07socigoog',
    'reportmarlborou00unkngoog',
    'reportmarlborou02unkngoog',
]

for ident in idents:
    try:
        murl = f'https://archive.org/metadata/{ident}/files'
        with urllib.request.urlopen(urllib.request.Request(murl, headers={'User-Agent': 'Mozilla/5.0'}), timeout=15) as r:
            files = json.loads(r.read().decode('utf-8')).get('result', [])
        txt_files = [f['name'] for f in files if f['name'].endswith('_djvu.txt')]
        if not txt_files:
            print(f"{ident}: NO _djvu.txt (files={[f['name'] for f in files[:5]]})")
            continue
        turl = f'https://archive.org/download/{ident}/{txt_files[0]}'
        with urllib.request.urlopen(urllib.request.Request(turl, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25) as r:
            txt = r.read().decode('utf-8', errors='replace')
        # Find report titles / years
        reports = re.findall(r'(?:REPORT|No\.?\s*\d{1,3})[^\n]{0,80}(?:18[6-9]\d|19[0-6]\d)', txt, re.I)
        yrs = sorted(set(re.findall(r'\b(18[6-9]\d|19[0-6]\d)\b', txt)))
        # Check for "SUMMARY" or "METEOROLOGICAL" or "20 years" / "30 years" / "50 years"
        summaries = re.findall(r'.{0,40}(?:Summary of Meteorological|Meteorological Summary|Mean Temp|Adopted Mean|years.{0,20}1865|1884.{0,30}189|1900.{0,30}191).{0,60}', txt, re.I)
        print(f"\n=== {ident} ({len(txt):,} chars) ===")
        print(f"  Header snippet: {txt[:300].replace(chr(10),' ')}")
        print(f"  Report hits ({len(reports)}): {reports[:6]}")
        print(f"  Summary hits ({len(summaries)}): {summaries[:4]}")
    except Exception as e:
        print(f"\n=== {ident}: ERROR {e} ===")
