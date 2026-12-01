import os, fitz
from PIL import Image, ImageDraw

PDF_DIR = os.path.join(os.environ.get("SCRATCH_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scratch")), 'scratch', 'mwr_pdfs')
ANN_DIR = os.path.join(PDF_DIR, 'annual_1905_1920')
os.makedirs(ANN_DIR, exist_ok=True)

REMAINING = {
    1908: [122],
    1912: [144],
    1913: [160],
    1914: [167],
    1915: [174],
    1916: [164],
    1917: [170, 171],
    1918: [170],
    1919: [164],
}

for yr, pnums in REMAINING.items():
    doc = fitz.open(os.path.join(PDF_DIR, f'MWR_{yr}.pdf'))
    for pnum in pnums:
        pix = doc[pnum - 1].get_pixmap(dpi=220)
        out_p = os.path.join(ANN_DIR, f'MWR_{yr}_p{pnum}.jpg')
        Image.frombytes('RGB', [pix.width, pix.height], pix.samples).save(out_p, quality=92)
        print(f"Rendered {out_p} ({pix.width}x{pix.height})")
    doc.close()

# Also build compact visual page-index of ALL pages (top 20% title strip!) for 1884, 1885, 1886 so we spot all 12 Table II pages in 1 glance!
# Better: Table II is always the page with a tall thin single-column table of ~45 stations right before a map!
# Let's render tiny 120x160 thumbs of every page of 1884, 1885, 1886 (15 cols x 14 rows = 1800x2240 px -> 1 single sheet per year!)
for yr in [1884, 1885, 1886]:
    doc = fitz.open(os.path.join(PDF_DIR, f'MWR_{yr}.pdf'))
    n = len(doc)
    tw, th = 115, 155
    cols = 15
    rows = (n + cols - 1) // cols
    canvas = Image.new('RGB', (cols*tw, rows*th), (240, 240, 240))
    for p in range(n):
        pix = doc[p].get_pixmap(dpi=25)
        im = Image.frombytes('RGB', [pix.width, pix.height], pix.samples).resize((tw, th), Image.LANCZOS)
        dr = ImageDraw.Draw(im)
        dr.rectangle([0, 0, 44, 15], fill=(255, 255, 0))
        dr.text((2, 2), str(p+1), fill=(0, 0, 0))
        canvas.paste(im, ((p % cols)*tw, (p // cols)*th))
    doc.close()
    out_p = os.path.join(PDF_DIR, 'finder', f'index_{yr}.jpg')
    canvas.save(out_p, quality=80)
    print(f"Saved {out_p} ({n} pages)")
