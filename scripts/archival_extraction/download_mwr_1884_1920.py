import os, time, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
import fitz
from PIL import Image

OUT_DIR = os.path.join(os.environ.get("SCRATCH_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scratch")), 'scratch', 'mwr_pdfs')
THUMBS_DIR = os.path.join(OUT_DIR, 'thumbs')
os.makedirs(THUMBS_DIR, exist_ok=True)

ASSETS = {
    1884: 'IO_ed11c496-496b-49d1-b50f-97a0d3641ae8',
    1885: 'IO_1bbe0b0e-fb2a-4107-b833-5dc51fe42398',
    1886: 'IO_88a7e67e-b013-422a-a546-62a5bc246304',
    1905: 'IO_751c282a-1124-49c8-bbaa-470d5f4191c5',
    1906: 'IO_1cd9b908-b7bd-49e8-a54d-92b0af0ee424',
    1907: 'IO_61165e6c-7cd6-4592-b005-0c5e6093f2e2',
    1908: 'IO_0fd5829c-4b5a-4212-a0b4-33669acdd741',
    1909: 'IO_761808b0-8558-4029-b790-9366b656a8f2',
    1910: 'IO_d484363a-aac8-475d-ab26-6ff7cbec2d1c',
    1911: 'IO_b4d7df78-a1e7-4a26-a6fd-c43c7c90a18a',
    1912: 'IO_27238f17-0ca2-41c9-bdfa-43e8036cf8aa',
    1913: 'IO_a4e9240f-e4a9-4431-948d-97c37995b76c',
    1914: 'IO_ccb8fcfc-ae84-4262-ab5b-cb6fc7644a92',
    1915: 'IO_a8986739-351f-46c8-ab34-3cdd30d2ec4a',
    1916: 'IO_f8c34805-11cf-4680-b728-552689dac79c',
    1917: 'IO_e686790d-c2c0-4d3e-a6a6-1bcfde2471a6',
    1918: 'IO_530a9424-7d6e-4bda-9d7a-881173aa32d6',
    1919: 'IO_a7cdc345-79c1-4ddb-bb6a-9dda5fbcc514',
    1920: 'IO_3fba8b29-108f-43b8-a8d3-49cd7809cf01',
}

def download_one(yr, io_id):
    fp = os.path.join(OUT_DIR, f'MWR_{yr}.pdf')
    if os.path.exists(fp) and os.path.getsize(fp) > 500_000:
        return yr, fp, os.path.getsize(fp), 'cached'
    url = f'https://digital.nmla.metoffice.gov.uk/download/file/{io_id}'
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            if data[:4] != b'%PDF':
                raise ValueError(f'Not PDF: {data[:20]}')
            with open(fp, 'wb') as f:
                f.write(data)
            return yr, fp, len(data), 'downloaded'
        except Exception as e:
            if attempt == 2:
                return yr, fp, 0, f'FAILED: {e}'
            time.sleep(2 * (attempt + 1))

print(f"Downloading {len(ASSETS)} Met Office MWR PDFs (3 workers)...")
results = {}
with ThreadPoolExecutor(max_workers=3) as ex:
    futs = {ex.submit(download_one, yr, io_id): yr for yr, io_id in ASSETS.items()}
    for fut in as_completed(futs):
        yr, fp, sz, status = fut.result()
        results[yr] = (fp, sz, status)
        print(f"  MWR_{yr}: {status} ({sz/1e6:.1f} MB)", flush=True)

print("\n=== INSPECTING PAGE COUNTS & TEXT HITS ===")
for yr in sorted(ASSETS):
    fp, sz, status = results[yr]
    if sz == 0: continue
    doc = fitz.open(fp)
    n = len(doc)
    hits = []
    # Scan last 25 pages for 1905-1920, or whole doc for 1884-1886
    start_p = 0 if yr < 1900 else max(0, n - 25)
    for i in range(start_p, n):
        txt = doc[i].get_text()
        if 'marlborough' in txt.lower():
            hits.append(i + 1)
    print(f"  MWR_{yr}: {n:3d} pages | OCR 'Marlborough' hits in [{start_p+1}..{n}]: {hits}", flush=True)
    doc.close()
