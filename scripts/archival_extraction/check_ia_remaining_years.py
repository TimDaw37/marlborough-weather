import urllib.request, json, re

idents = ['reportmarlborou02socigoog', 'reportmarlborou04socigoog', 'reportmarlborou07socigoog', 'reportmarlborou00unkngoog', 'reportmarlborou02unkngoog']
for ident in idents:
    murl = f'https://archive.org/metadata/{ident}/files'
    with urllib.request.urlopen(urllib.request.Request(murl, headers={'User-Agent': 'Mozilla/5.0'}), timeout=15) as r:
        files = json.loads(r.read().decode('utf-8')).get('result', [])
    txt_files = [f['name'] for f in files if f['name'].endswith('_djvu.txt')]
    if not txt_files: continue
    turl = f'https://archive.org/download/{ident}/{txt_files[0]}'
    with urllib.request.urlopen(urllib.request.Request(turl, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25) as r:
        txt = r.read().decode('utf-8', errors='replace')
    # Count frequencies of years 1864..1930
    yrs = re.findall(r'\b(18[6-9]\d|19[0-3]\d)\b', txt)
    counts = {}
    for y in yrs:
        counts[y] = counts.get(y, 0) + 1
    top = sorted(counts.items(), key=lambda x: -x[1])[:10]
    # Also find "REPORT OF THE MARLBOROUGH" title pages
    titles = [m.group(0).replace('\n',' ') for m in re.finditer(r'REPORT\s+OF\s+THE[\s\S]{0,140}', txt, re.I)][:4]
    print(f"=== {ident} ===")
    print("  Top years:", top)
    for t in titles:
        print("  Title:", t[:130])
