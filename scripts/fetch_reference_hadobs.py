import os, re, urllib.request

REF_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'reference')
os.makedirs(REF_DIR, exist_ok=True)

def dl(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read()

# 1. HadCET monthly mean temperature (1659-present)
cet = dl("https://www.metoffice.gov.uk/hadobs/hadcet/data/meantemp_monthly_totals.txt")
open(os.path.join(REF_DIR, "hadcet_monthly.txt"), "wb").write(cet)
print("Saved hadcet_monthly.txt:", len(cet), "bytes")

# 2. Discover & download HadUKP monthly precipitation (SWEP, SEEP, EWP, CEP)
html = dl("https://www.metoffice.gov.uk/hadobs/hadukp/data/download.html").decode("utf-8", errors="replace")
links = sorted(set(re.findall(r'href=["\']([^"\']*\.txt)["\']', html)))
print("HadUKP txt links:", [l for l in links if "monthly" in l.lower()][:20])

for l in links:
    if any(k in l for k in ("HadSWEP_monthly", "HadSEEP_monthly", "HadEWP_monthly", "HadCEP_monthly")):
        full_url = l if l.startswith("http") else f"https://www.metoffice.gov.uk/hadobs/hadukp/data/{l.lstrip('./')}"
        fname = os.path.basename(l)
        try:
            b = dl(full_url)
            open(os.path.join(REF_DIR, fname), "wb").write(b)
            print(f"  Saved {fname}: {len(b)} bytes")
        except Exception as e:
            print(f"  ERR {full_url}: {e}")
