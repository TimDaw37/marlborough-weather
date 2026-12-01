import os, fitz
from PIL import Image, ImageDraw

PDF_DIR = os.path.join(os.environ.get("SCRATCH_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scratch")), 'scratch', 'mwr_pdfs')
ANN_DIR = os.path.join(PDF_DIR, 'annual_1905_1920')
os.makedirs(ANN_DIR, exist_ok=True)

# 1. Quick finder for 1908 p.113-122 + 1914 p.164-171 + 1913 p.158-163
def make_mini_finder(items, out_name):
    tw, th = 260, 360
    cells = []
    for yr, pages in items:
        doc = fitz.open(os.path.join(PDF_DIR, f'MWR_{yr}.pdf'))
        for p in pages:
            if p < 1 or p > len(doc): continue
            page = doc[p-1]
            r = page.rect
            clip = fitz.Rect(0, 0, r.width * 0.45, r.height * 0.95)
            pix = page.get_pixmap(dpi=80, clip=clip)
            im = Image.frombytes('RGB', [pix.width, pix.height], pix.samples).resize((tw, th), Image.LANCZOS)
            dr = ImageDraw.Draw(im)
            dr.rectangle([0, 0, 120, 24], fill=(255, 255, 0))
            dr.text((4, 4), f"{yr} p.{p}", fill=(0, 0, 0))
            cells.append(im)
        doc.close()
    cols = 6
    rows = (len(cells) + cols - 1) // cols
    canvas = Image.new('RGB', (cols*tw, rows*th), (240,240,240))
    for i, im in enumerate(cells):
        canvas.paste(im, ((i%cols)*tw, (i//cols)*th))
    p = os.path.join(PDF_DIR, 'finder', out_name)
    canvas.save(p, quality=88)
    print("Saved:", p)

make_mini_finder([
    (1908, range(115, 123)),
    (1912, [142, 143, 144, 145]),
    (1913, [158, 159, 160, 161, 162]),
    (1914, [166, 167, 168, 169, 170, 171]),
    (1915, [172, 173, 174, 175]),
    (1916, [163, 164, 165, 166]),
    (1917, [169, 170, 171, 172]),
    (1918, [169, 170, 171, 172]),
    (1919, [163, 164, 165, 166]),
], 'find_exact_1908_1919.jpg')

# 2. Immediately render high-res full pages for the ALREADY 100% CONFIRMED years:
# 1905 p.105, 1906 p.105, 1907 p.106, 1909 p.136, 1910 p.136, 1911 p.136, 1920 p.189
CONFIRMED = {
    1905: 105,
    1906: 105,
    1907: 106,
    1909: 136,
    1910: 136,
    1911: 136,
    1920: 189,
}
for yr, pnum in CONFIRMED.items():
    doc = fitz.open(os.path.join(PDF_DIR, f'MWR_{yr}.pdf'))
    pix = doc[pnum - 1].get_pixmap(dpi=220)
    out_p = os.path.join(ANN_DIR, f'MWR_{yr}_p{pnum}.jpg')
    Image.frombytes('RGB', [pix.width, pix.height], pix.samples).save(out_p, quality=92)
    doc.close()
    print(f"Rendered {out_p} ({pix.width}x{pix.height})")
