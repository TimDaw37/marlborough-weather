import os, fitz
from PIL import Image, ImageDraw

PDF_DIR = os.path.join(os.environ.get("SCRATCH_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scratch")), 'scratch', 'mwr_pdfs')
ANN_DIR = os.path.join(PDF_DIR, 'annual_1905_1920')
MO_DIR = os.path.join(PDF_DIR, 'monthly_1884_1886')
os.makedirs(MO_DIR, exist_ok=True)

# 1. Render 1917 p.166 & 1918 p.166 (and 165 just in case)
for yr in (1917, 1918):
    doc = fitz.open(os.path.join(PDF_DIR, f'MWR_{yr}.pdf'))
    for pnum in (165, 166):
        pix = doc[pnum - 1].get_pixmap(dpi=220)
        out_p = os.path.join(ANN_DIR, f'MWR_{yr}_p{pnum}.jpg')
        Image.frombytes('RGB', [pix.width, pix.height], pix.samples).save(out_p, quality=92)
        print(f"Rendered {out_p}")
    doc.close()

# 2. Extract 1884, 1885, 1886 monthly Table II strips (Header + middle band containing MARLBOROUGH!)
# Let's first verify where MARLBOROUGH sits vertically on 1884 p.18 by saving full p.18 AND building full montages of the 35%-75% band (alphabetical 'M' is dead center ~50-60% down the page!)
PAGES_84_86 = {
    1884: [18, 40, 54, 68, 82, 96, 108, 122, 136, 152, 166, 182],
    1885: [14, 30, 46, 62, 78, 94, 108, 124, 140, 158, 174, 190],
    1886: [16, 32, 48, 64, 80, 94, 110, 124, 140, 156, 170, 188],
}
MONTHS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

for yr, pnums in PAGES_84_86.items():
    doc = fitz.open(os.path.join(PDF_DIR, f'MWR_{yr}.pdf'))
    strips = []
    # Grab header from Jan page
    p0 = doc[pnums[0] - 1]
    r0 = p0.rect
    hpix = p0.get_pixmap(dpi=200, clip=fitz.Rect(0, r0.height*0.03, r0.width, r0.height*0.21))
    him = Image.frombytes('RGB', [hpix.width, hpix.height], hpix.samples)
    strips.append(('HEADER', him))
    for mo, pnum in zip(MONTHS, pnums):
        page = doc[pnum - 1]
        r = page.rect
        # Grab y = 0.48 to 0.68 (Marlborough is alphabetical 'M' between Llandudno and Nairn/Oxford!)
        # Wait: let's be extra generous (0.45 to 0.72) on first pass? Actually 12 strips * 0.20 height = ~4500 px tall — let's do 2 montages of 6 months each (Jan-Jun & Jul-Dec) with 0.44..0.70 so Marlborough is 100% guaranteed inside AND razor-sharp!!
        clip = fitz.Rect(0, r.height*0.44, r.width, r.height*0.70)
        pix = page.get_pixmap(dpi=190, clip=clip)
        im = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
        dr = ImageDraw.Draw(im)
        dr.rectangle([0, 0, 150, 32], fill=(255, 255, 0))
        dr.text((6, 7), f"{yr} {mo} (p.{pnum})", fill=(0, 0, 0))
        strips.append((mo, im))
    doc.close()

    # Save 2 crisp half-year montages (Jan-Jun and Jul-Dec) per year!
    for half_name, idxs in [('H1_Jan_Jun', range(1, 7)), ('H2_Jul_Dec', range(7, 13))]:
        items = [strips[0][1]] + [strips[i][1] for i in idxs]
        w = max(im.width for im in items)
        h = sum(im.height + 6 for im in items)
        canvas = Image.new('RGB', (w, h), (220, 220, 220))
        y = 0
        for im in items:
            canvas.paste(im, (0, y))
            y += im.height + 6
        out_p = os.path.join(MO_DIR, f'MWR_{yr}_{half_name}.jpg')
        canvas.save(out_p, quality=90)
        print(f"Saved {out_p} ({canvas.size})")
