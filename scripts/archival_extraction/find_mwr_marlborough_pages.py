import os, fitz
from PIL import Image, ImageDraw

PDF_DIR = os.path.join(os.environ.get("SCRATCH_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scratch")), 'scratch', 'mwr_pdfs')
FIND_DIR = os.path.join(PDF_DIR, 'finder')
os.makedirs(FIND_DIR, exist_ok=True)

# For each year 1905-1920, render small thumbnails (160x220) of the last 24 pages with page numbers stamped
# Grouped 2 years per sheet (48 thumbs = 8 cols x 6 rows = ~1300x1400 px -> super legible!)
def make_finder_sheet(years, tail_n=24, out_name='finder.jpg'):
    cols = 8
    tw, th = 210, 290
    all_cells = []
    for yr in years:
        doc = fitz.open(os.path.join(PDF_DIR, f'MWR_{yr}.pdf'))
        n = len(doc)
        start = max(0, n - tail_n)
        for p in range(start, n):
            page = doc[p]
            # Render just the LEFT 45% of page (station names + District 5 headers!) for super legibility!
            r = page.rect
            clip = fitz.Rect(0, 0, r.width * 0.48, r.height * 0.95)
            pix = page.get_pixmap(dpi=65, clip=clip)
            im = Image.frombytes('RGB', [pix.width, pix.height], pix.samples).resize((tw, th), Image.LANCZOS)
            dr = ImageDraw.Draw(im)
            dr.rectangle([0, 0, 115, 22], fill=(255, 255, 0))
            dr.text((4, 4), f"{yr} p.{p+1}", fill=(0, 0, 0))
            all_cells.append(im)
        doc.close()
    rows = (len(all_cells) + cols - 1) // cols
    canvas = Image.new('RGB', (cols * tw, rows * th), (240, 240, 240))
    for idx, im in enumerate(all_cells):
        canvas.paste(im, ((idx % cols) * tw, (idx // cols) * th))
    out_p = os.path.join(FIND_DIR, out_name)
    canvas.save(out_p, quality=85)
    print(f"Saved {out_p} ({canvas.size}, {len(all_cells)} cells)")

# Notice: for 1905-1907 Annual Summary is in last 8 pages; 1908-1912 last 12; 1913-1920 last 24!
make_finder_sheet([1905, 1906, 1907, 1908], tail_n=10, out_name='find_1905_1908.jpg')
make_finder_sheet([1909, 1910, 1911, 1912], tail_n=12, out_name='find_1909_1912.jpg')
make_finder_sheet([1913, 1914, 1915, 1916], tail_n=24, out_name='find_1913_1916.jpg')
make_finder_sheet([1917, 1918, 1919, 1920], tail_n=24, out_name='find_1917_1920.jpg')

# Also check pages 1-24 of 1884 to see monthly layout!
doc84 = fitz.open(os.path.join(PDF_DIR, 'MWR_1884.pdf'))
tw, th = 210, 290
cells = []
for p in range(0, 24):
    page = doc84[p]
    r = page.rect
    clip = fitz.Rect(0, 0, r.width * 0.55, r.height * 0.95)
    pix = page.get_pixmap(dpi=65, clip=clip)
    im = Image.frombytes('RGB', [pix.width, pix.height], pix.samples).resize((tw, th), Image.LANCZOS)
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, 115, 22], fill=(255, 255, 0))
    dr.text((4, 4), f"1884 p.{p+1}", fill=(0, 0, 0))
    cells.append(im)
doc84.close()
canvas = Image.new('RGB', (8 * tw, 3 * th), (240, 240, 240))
for idx, im in enumerate(cells):
    canvas.paste(im, ((idx % 8) * tw, (idx // 8) * th))
out_84 = os.path.join(FIND_DIR, 'find_1884_jan.jpg')
canvas.save(out_84, quality=85)
print(f"Saved {out_84}")
