import os, re, json, urllib.request, urllib.parse
import xml.etree.ElementTree as ET

SCRATCH = os.path.join(os.environ.get("SCRATCH_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scratch")), 'scratch')
xml_path = os.path.join(SCRATCH, 'marlborough_nhs', 'xml', 'reportmarlborou01unkngoog_djvu.xml')

print("=== 1. FULL PRESTON 123-SPECIES PAGE MAP (obj[120]..obj[181]) ===")
tree = ET.parse(xml_path)
objs = tree.getroot().findall('.//OBJECT')
for idx in range(120, 182):
    words = [w.text for w in objs[idx].findall('.//WORD') if w.text]
    txt = ' '.join(words)
    # Find numbered species headers like "1. Anemone nemorosa"
    matches = re.findall(r'\b(\d{1,3})[.,]\s+([A-Z][a-zA-Z\-]+\s+[a-zA-Z\-]+[^0-9]{0,35})', txt)
    # Also just show first 90 chars + second half around "First flower"
    parts = re.split(r'(?=No\.\s*of\s*Rainy)', txt)
    sp1 = txt[:95]
    sp2 = ''
    if len(parts) >= 2:
        # Second species starts right after first table's rainy days numbers
        m2 = re.search(r'(?:2\d|1\d|\d)\s+(\d{1,3}[.,*]\s+[A-Za-z][^0-9]{5,70})', parts[1])
        if m2:
            sp2 = m2.group(1)[:85]
        else:
            sp2 = parts[1][40:130]
    print(f"  leaf{idx}: [1] {sp1[:75]}  ||  [2] {sp2[:75]}")

print("\n=== 2. INTERNET ARCHIVE API SEARCH FOR 1884-1920 MARLBOROUGH / METEOROLOGICAL RECORD ===")
queries = [
    '("Marlborough College Natural History Society") AND mediatype:texts',
    '("Meteorological Record" AND "Royal Meteorological Society") AND mediatype:texts',
    '("Monthly Weather Report" AND "Meteorological Office") AND mediatype:texts',
    '("British Rainfall") AND date:[1884 TO 1920] AND mediatype:texts',
]
for q in queries:
    url = 'https://archive.org/advancedsearch.php?q=' + urllib.parse.quote(q) + '&fl[]=identifier,title,date,creator&rows=25&output=json'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode('utf-8'))
        docs = data.get('response', {}).get('docs', [])
        print(f"\nQuery: {q} -> {data.get('response',{}).get('numFound',0)} hits (showing {len(docs)}):")
        for d in docs[:15]:
            print(f"  {d.get('identifier')} | {d.get('date')} | {d.get('title')}")
    except Exception as e:
        print(f"  Error for {q}: {e}")
