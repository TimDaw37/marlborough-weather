import os, json, urllib.request, urllib.parse, time

SCRATCH = os.path.join(os.environ.get("SCRATCH_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scratch")), 'scratch')
PRESTON_DIR = os.path.join(SCRATCH, 'preston_phenology')
os.makedirs(PRESTON_DIR, exist_ok=True)

print("=== 1. ALL 'reportmarlborou*' AND MARLBOROUGH NHS VOLUMES ON INTERNET ARCHIVE ===")
q = 'identifier:reportmarlborou* OR title:"Marlborough College Natural History"'
url = 'https://archive.org/advancedsearch.php?q=' + urllib.parse.quote(q) + '&fl[]=identifier,title,date,volume,description&rows=50&output=json'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=20) as resp:
    data = json.loads(resp.read().decode('utf-8'))
docs = data.get('response', {}).get('docs', [])
print(f"Found {len(docs)} items:")
for d in sorted(docs, key=lambda x: x.get('identifier','')):
    ident = d.get('identifier')
    # Also fetch metadata for each reportmarlborou* item to see exact years/volume!
    meta_str = ""
    if ident.startswith('reportmarlborou'):
        try:
            murl = f'https://archive.org/metadata/{ident}/metadata'
            with urllib.request.urlopen(urllib.request.Request(murl, headers={'User-Agent': 'Mozilla/5.0'}), timeout=15) as mr:
                md = json.loads(mr.read().decode('utf-8')).get('result', {})
            meta_str = f" | vol={md.get('volume')} | pub={md.get('date')} | desc={str(md.get('description',''))[:100]}"
        except Exception as e:
            meta_str = f" | err={e}"
    print(f"  {ident} | {d.get('date')} | {d.get('title','')[:60]}{meta_str}")

print("\n=== 2. DOWNLOADING PRESTON 1865-1873 PHENOLOGY SCANS (reportmarlborou01unkngoog) ===")
# Let's check exact species on leaves 120, 121, 123, 126, 132, 140, 144, 158, 166, 170, 174, 175
# Wait: also check leaf 148-152 for Hawthorn / Elder / Primrose? Let's first check index leaves 117-119!
leaves = [111, 112, 117, 118, 119, 120, 121, 123, 126, 132, 140, 144, 166, 170, 174, 175]
for lf in leaves:
    out_p = os.path.join(PRESTON_DIR, f'leaf{lf:03d}.jpg')
    if os.path.exists(out_p) and os.path.getsize(out_p) > 5000:
        print(f"  Already have leaf{lf:03d}.jpg")
        continue
    iurl = f'https://archive.org/download/reportmarlborou01unkngoog/page/leaf{lf}_w1800.jpg'
    try:
        req = urllib.request.Request(iurl, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=20) as resp:
            img = resp.read()
        with open(out_p, 'wb') as f:
            f.write(img)
        print(f"  Downloaded leaf{lf:03d}.jpg ({len(img):,} bytes)")
        time.sleep(0.25)
    except Exception as e:
        print(f"  Failed leaf{lf}: {e}")
