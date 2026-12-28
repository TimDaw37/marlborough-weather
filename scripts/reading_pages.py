"""Render the archive's reading documents as HTML pages under docs/."""
import html as htmlmod
import os
import re
from urllib.parse import quote

SITE_URL = "https://timdaw37.github.io/marlborough-weather/"
SITE_NAME = "A Wiltshire Weather Archive"
AUTHOR = "Tim Daw, Sarsen.org"
# A chart made by this archive (charts/fig5), used for link previews. No third-party images.
OG_IMAGE = "https://raw.githubusercontent.com/TimDaw37/marlborough-weather/main/charts/fig5_marlborough_1865_2025.png"
OG_IMAGE_ALT = "Marlborough annual mean temperature and rainfall, 1865 to 2025"
_FAVICON_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' rx='6' fill='#1b4965'/>"
    "<polyline points='4,22 10,18 15,20 21,12 28,8' fill='none' stroke='#f4d58d' stroke-width='3' stroke-linecap='round' "
    "stroke-linejoin='round'/></svg>"
)
FAVICON = "data:image/svg+xml," + quote(_FAVICON_SVG, safe="")

NBSP = "\u00a0"


def tidy_text(html_text):
    """Keep initials together with the surname so a name never breaks across lines."""
    for name in ("R. A. U. Jennings", "T. E. Rogers"):
        html_text = html_text.replace(name, name.replace(" ", NBSP))
    return html_text


def site_meta(title, description, page="", og_image=None, og_image_alt=None, canonical=None, og_size=None):
    """<meta>, favicon and Open Graph tags shared by the index and the sub-pages."""
    e = lambda s: htmlmod.escape(s, quote=True)
    url = SITE_URL + page
    image = og_image or OG_IMAGE
    image_alt = og_image_alt or OG_IMAGE_ALT
    width, height = og_size or (2340, 1620)
    canon = canonical or url
    return (
        f'<meta name="description" content="{e(description)}">\n'
        f'<meta name="author" content="{e(AUTHOR)}">\n'
        f'<link rel="canonical" href="{e(canon)}">\n'
        f'<link rel="icon" href="{e(FAVICON)}">\n'
        f'<meta property="og:type" content="website">\n'
        f'<meta property="og:site_name" content="{e(SITE_NAME)}">\n'
        f'<meta property="og:locale" content="en_GB">\n'
        f'<meta property="og:title" content="{e(title)}">\n'
        f'<meta property="og:description" content="{e(description)}">\n'
        f'<meta property="og:url" content="{e(url)}">\n'
        f'<meta property="og:image" content="{e(image)}">\n'
        f'<meta property="og:image:alt" content="{e(image_alt)}">\n'
        f'<meta property="og:image:width" content="{width}">\n'
        f'<meta property="og:image:height" content="{height}">\n'
        f'<meta name="twitter:card" content="summary_large_image">\n'
        f'<meta name="twitter:title" content="{e(title)}">\n'
        f'<meta name="twitter:description" content="{e(description)}">\n'
        f'<meta name="twitter:image" content="{e(image)}">'
    )

from md_to_html import md_to_html

DOC_CSS = """
  :root {
    --bg: #faf8f4;
    --surface: #ffffff;
    --ink: #1b2430;
    --muted: #3f4a5a;
    --border: #e2dcd2;
    --navy: #1b4965;
    --amber: #ca6702;
    --col: 46rem;
  }
  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  html, body { overflow-x: clip; max-width: 100%; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    line-height: 1.55;
  }
  body.wide { --col: 72rem; }
  header.hero {
    background: linear-gradient(135deg, #16384f 0%, #1b4965 55%, #245f73 100%);
    color: #fff;
    padding: 1.15rem 1.25rem 1.25rem;
    border-bottom: 4px solid var(--amber);
  }
  header.hero .hero-inner,
  main.doc,
  footer .foot-inner {
    max-width: var(--col);
    margin-left: auto;
    margin-right: auto;
  }
  header.hero a.back {
    color: #f4d58d;
    text-decoration: none;
    font-weight: 600;
    font-size: 0.95rem;
  }
  header.hero a.back:hover { text-decoration: underline; }
  header.hero h1 {
    font-family: Georgia, "Times New Roman", serif;
    font-size: clamp(1.35rem, 4.2vw, 2rem);
    margin: 0.45rem 0 0;
    font-weight: 700;
    line-height: 1.25;
  }
  main.doc {
    padding: 1.4rem 1.25rem 3rem;
    overflow-wrap: break-word;
  }
  main.doc img {
    max-width: 100%;
    height: auto;
    cursor: zoom-in;
    border-radius: 8px;
  }
  main.doc figure.chart-fig { margin: 1rem 0 1.2rem; }
  main.doc figure.chart-fig figcaption,
  .zoom-hint {
    display: block;
    margin-top: 0.35rem;
    color: var(--muted);
    font-size: 0.82rem;
  }
  main.doc h1, main.doc h2, main.doc h3, main.doc h4 {
    font-family: Georgia, "Times New Roman", serif;
    color: var(--navy);
    line-height: 1.3;
  }
  main.doc h1 { font-size: 1.6rem; }
  main.doc h2 {
    font-size: 1.35rem;
    border-top: 1px solid var(--border);
    padding-top: 1.15rem;
    margin-top: 1.6rem;
    scroll-margin-top: 1.1rem;
  }
  main.doc h3 { font-size: 1.12rem; margin-top: 1.2rem; }
  main.doc p, main.doc li { font-size: 1.02rem; }
  main.doc a { color: var(--navy); overflow-wrap: break-word; text-underline-offset: 0.14em; }
  main.doc blockquote {
    margin: 1rem 0;
    padding: 0.15rem 0 0.15rem 1rem;
    border-left: 4px solid var(--amber);
    color: #333;
    font-style: italic;
  }
  main.doc code {
    font-size: 0.88em;
    background: #efeae2;
    padding: 0.1em 0.3em;
    border-radius: 3px;
    overflow-wrap: break-word;
  }
  main.doc pre {
    overflow-x: auto;
    overflow-wrap: normal;
    background: #efeae2;
    padding: 0.8rem 1rem;
    border-radius: 6px;
    font-size: 0.82rem;
  }
  main.doc pre code { background: none; padding: 0; overflow-wrap: normal; white-space: pre; }
  main.doc pre { max-width: 100%; box-sizing: border-box; }
  .table-wrap { margin: 1rem 0; max-width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; }
  table.data { width: 100%; max-width: 100%; table-layout: fixed; border-collapse: collapse; font-size: 0.88rem; }
  table.data th, table.data td {
    padding: 0.45rem 0.6rem;
    border-bottom: 1px solid var(--border);
    text-align: left;
    vertical-align: top;
    overflow-wrap: break-word;
    word-break: normal;
    hyphens: manual;
  }
  table.data td.num, table.data th.num, table.data td:first-child { white-space: nowrap; }
  table.data th { background: #f5f2ec; color: var(--navy); font-weight: 700; }
  nav.page-nav {
    display: flex;
    flex-wrap: wrap;
    gap: 0.3rem;
    margin: 0.7rem 0 0;
  }
  nav.page-nav a {
    color: #f4d58d;
    text-decoration: none;
    font-size: 0.78rem;
    font-weight: 700;
    padding: 0.28rem 0.55rem;
    border: 1px solid rgba(244,213,141,0.45);
    border-radius: 999px;
  }
  nav.page-nav a:hover, nav.page-nav a[aria-current="page"] {
    background: rgba(255,255,255,0.12);
    color: #fff;
  }
  nav.year-jump { display: flex; flex-wrap: wrap; gap: 0.3rem; margin: 0 0 1.4rem; }
  nav.year-jump a {
    display: inline-block;
    padding: 0.28rem 0.5rem;
    background: #fff;
    border: 1px solid var(--border);
    border-radius: 4px;
    color: var(--navy);
    text-decoration: none;
    font-size: 0.86rem;
    font-variant-numeric: tabular-nums;
  }
  nav.year-jump a:hover { background: #f5f2ec; }
  nav.toc {
    background: #fff;
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 0.85rem 1rem 0.7rem;
    margin: 0 0 1.3rem;
  }
  nav.toc .toc-label {
    margin: 0 0 0.4rem;
    font-size: 0.74rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--muted);
    font-weight: 700;
  }
  nav.toc ul { margin: 0; padding-left: 1.15rem; }
  nav.toc li { margin: 0.18rem 0; }
  nav.toc a { color: var(--navy); text-decoration: none; font-weight: 600; font-size: 0.92rem; }
  nav.toc a:hover { text-decoration: underline; }
  .verdict {
    background: #fff;
    border: 1px solid var(--border);
    border-left: 4px solid var(--amber);
    border-radius: 10px;
    padding: 0.95rem 1.1rem;
    margin: 0 0 1.2rem;
    box-shadow: 0 2px 8px rgba(27,36,48,0.04);
  }
  .verdict p { margin: 0; }
  .meta-block {
    margin-top: 2rem;
    padding: 0.9rem 1rem;
    background: #f5f2ec;
    border-radius: 8px;
    color: var(--muted);
    font-size: 0.9rem;
  }
  .meta-block p { margin: 0.35rem 0; font-size: 0.9rem; }
  footer {
    text-align: center;
    color: var(--muted);
    font-size: 0.85rem;
    padding: 1.4rem 1rem 2.2rem;
    border-top: 1px solid var(--border);
  }
  footer a.back { color: var(--navy); font-weight: 600; text-decoration: none; }
  footer a.back:hover { text-decoration: underline; }
  .to-top {
    position: fixed;
    right: 0.9rem;
    bottom: 0.9rem;
    z-index: 30;
    display: none;
    background: var(--navy);
    color: #fff;
    text-decoration: none;
    font-size: 0.78rem;
    font-weight: 700;
    padding: 0.45rem 0.7rem;
    border-radius: 999px;
    box-shadow: 0 4px 14px rgba(27,36,48,0.18);
  }
  .to-top.show { display: inline-block; }
  .lightbox {
    display: none;
    position: fixed;
    inset: 0;
    z-index: 80;
    background: rgba(16, 28, 40, 0.88);
    align-items: center;
    justify-content: center;
    padding: 1.2rem;
    cursor: zoom-out;
  }
  .lightbox.open { display: flex; }
  .lightbox img {
    max-width: min(96vw, 1400px);
    max-height: 92vh;
    width: auto;
    height: auto;
    border-radius: 6px;
    box-shadow: 0 12px 40px rgba(0,0,0,0.35);
    cursor: zoom-out;
    background: #fff;
  }
  @media (max-width: 700px) {
    table.data { font-size: 0.82rem; table-layout: fixed; width: 44rem; min-width: 44rem; }
  }
  @media (max-width: 600px) {
    header.hero { padding: 1rem 1.1rem 1.1rem; }
    main.doc { padding: 1.1rem 1.05rem 2.4rem; }
    main.doc p, main.doc li { font-size: 1rem; }
  }
"""

LIGHTBOX_HTML = """
<div class="lightbox" id="lightbox" hidden>
  <img alt="">
</div>
<a class="to-top" href="#top" id="toTop">Back to top</a>
<script>
(function () {
  const box = document.getElementById('lightbox');
  const pic = box.querySelector('img');
  function openLb(img) {
    pic.src = img.currentSrc || img.src;
    pic.alt = img.alt || '';
    box.hidden = false;
    box.classList.add('open');
    document.body.style.overflow = 'hidden';
  }
  function closeLb() {
    box.classList.remove('open');
    box.hidden = true;
    pic.removeAttribute('src');
    document.body.style.overflow = '';
  }
  document.querySelectorAll('main img').forEach(img => {
    img.tabIndex = 0;
    img.setAttribute('role', 'button');
    img.setAttribute('aria-label', (img.alt ? img.alt + '. ' : '') + 'Click to enlarge');
    img.addEventListener('click', () => openLb(img));
    img.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openLb(img); } });
  });
  box.addEventListener('click', closeLb);
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeLb(); });
  const topBtn = document.getElementById('toTop');
  const onScroll = () => topBtn.classList.toggle('show', window.scrollY > 600);
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
})();
</script>
"""


RAW = "https://raw.githubusercontent.com/TimDaw37/marlborough-weather/main/"
BLOB = "https://github.com/TimDaw37/marlborough-weather/blob/main/"
IMG_EXT = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp")
DOCS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")

def _is_image(path):
    return path.lower().split("?", 1)[0].endswith(IMG_EXT)

def rewrite_url(url, site_html, gh):
    raw = url.strip()
    if raw.startswith("<"):
        raw = raw.strip("<>")
    path, frag = raw, ""
    if "#" in raw and not raw.startswith("#"):
        path, frag = raw.split("#", 1)
        frag = "#" + frag
    elif raw.startswith("#"):
        return raw, ""
    site = "https://timdaw37.github.io/marlborough-weather"
    if path.rstrip("/") == site:
        return "index.html" + frag, ""
    if path.startswith(site + "/"):
        return path[len(site) + 1 :] + frag, ""
    rel = path[2:] if path.startswith("./") else path
    if rel in site_html:
        return site_html[rel] + frag, ""
    if rel.startswith(BLOB):
        inner = rel[len(BLOB):]
        if inner in site_html:
            return site_html[inner] + frag, ""
        if _is_image(inner):
            if os.path.isfile(os.path.join(DOCS_DIR, inner)):
                return inner + frag, ""
            return RAW + inner + frag, ""
        return rel + frag, ' target="_blank" rel="noopener"'
    if rel.startswith("http://") or rel.startswith("https://"):
        return rel + frag, ' target="_blank" rel="noopener"'
    if not rel.startswith(("mailto:", "#")):
        if _is_image(rel):
            if os.path.isfile(os.path.join(DOCS_DIR, rel)):
                return rel + frag, ""
            return RAW + rel + frag, ""
        return gh + rel + frag, ' target="_blank" rel="noopener"'
    return rel + frag, ""


def add_blank_targets(html_text):
    def repl(m):
        tag, href = m.group(0), m.group(1)
        if "target=" in tag:
            return tag
        if href.startswith(("http://", "https://")) and "timdaw37.github.io/marlborough-weather" not in href.lower():
            return tag[:-1] + ' target="_blank" rel="noopener">'
        return tag
    return re.sub(r'<a\s[^>]*href="([^"]*)"[^>]*>', repl, html_text)


def _plain(html_text):
    return re.sub(r"<[^>]+>", "", html_text)


def build_toc(body):
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body, flags=re.S)
    if len(heads) < 3:
        return ""
    items = "".join(
        f'<li><a href="#{htmlmod.escape(hid, quote=True)}">{_plain(title)}</a></li>'
        for hid, title in heads
    )
    return (
        '<nav class="toc" aria-label="On this page">'
        '<p class="toc-label">On this page</p>'
        f"<ul>{items}</ul></nav>\n"
    )


def polish_figures(body):
    def repl(m):
        img = m.group(0)
        if "chart-fig" in img:
            return img
        if "loading=" not in img:
            img = img.replace("<img ", '<img loading="lazy" ', 1)
        return (
            '<figure class="chart-fig">'
            + img
            + '<figcaption class="zoom-hint">Click the chart to enlarge</figcaption>'
            + "</figure>"
        )
    return re.sub(r"<img\b[^>]*>", repl, body)


PAGE_NAV = (
    ("index.html", "Home"),
    ("modern-data-audit.html", "Modern data audit"),
    ("methods.html", "Methods"),
    ("data-dictionary.html", "Data dictionary"),
    ("wanhm-summaries.html", "Summaries"),
    ("report.html", "Report"),
    ("https://timdaw37.github.io/marlborough-phenology/", "Phenology"),
)

READABLE_LABELS = {
    "METHODS.md": "Methods",
    "DATA_DICTIONARY.md": "Data dictionary",
    "CHANGELOG.md": "Changelog",
    "README.md": "About this archive",
    "MODERN_DATA_AUDIT.md": "Modern data audit",
    "WANHM_Weather_Records_Report.md": "The full report",
    "VERIFY_SAMPLES.md": "Verification samples",
    "PRE_PUBLISH_VERIFICATION.md": "Pre-publication checks",
    "CEDA_MIDAS_00891_Marlborough_Bug_Report.md": "CEDA MIDAS bug report",
}


def page_nav(current):
    links = []
    for href, label in PAGE_NAV:
        current_attr = ' aria-current="page"' if href == current else ""
        extra = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
        links.append(f'<a href="{href}"{current_attr}{extra}>{label}</a>')
    return '<nav class="page-nav" aria-label="Site pages">' + "".join(links) + "</nav>"


def readable_link_labels(body):
    for raw, nice in READABLE_LABELS.items():
        body = body.replace(f">{raw}</a>", f">{nice}</a>")
        body = body.replace(f">{raw} ", f">{nice} ")
    return body


def write_reading_pages(base, site_html, site_titles, wan_years, gh, site_desc=None):
    docs_dir = os.path.join(base, "docs")
    os.makedirs(docs_dir, exist_ok=True)
    back = '<a class="back" href="index.html">\u2190 A Wiltshire Weather Archive</a>'

    def _rw(url):
        return rewrite_url(url, site_html, gh)

    for src, dest in site_html.items():
        if src.startswith("web/"):
            continue
        src_fp = os.path.join(base, src)
        if not os.path.isfile(src_fp):
            print("skip missing", src)
            continue
        text = open(src_fp, encoding="utf-8").read()
        body = md_to_html(text, rewrite=_rw)
        title = site_titles.get(src) or dest
        body = re.sub(r"^<h1[^>]*>.*?</h1>\s*", "", body, count=1, flags=re.S)
        body = polish_figures(body)
        body = readable_link_labels(body)
        og_image = None
        og_alt = None
        og_size = None
        body_class = ""
        if dest == "modern-data-audit.html":
            body_class = ' class="wide"'
            og_image = "https://timdaw37.github.io/marlborough-weather/charts/fig11_splice_and_phenology_audit.png"
            og_alt = "1994–2025 HadUK-Grid splice and flowering-date audit"
            og_size = (2414, 2924)
        meta = site_meta(
            title + " \u2014 " + SITE_NAME,
            (site_desc or {}).get(src) or title,
            dest,
            og_image=og_image,
            og_image_alt=og_alt,
            og_size=og_size,
        )
        year_nav = ""
        if dest == "wanhm-summaries.html" and wan_years:
            links = "".join(f'<a href="#y{w["year"]}">{w["year"]}</a>' for w in wan_years)
            year_nav = f'<nav class="year-jump" aria-label="Jump to year">{links}</nav>\n'
        toc = "" if dest == "wanhm-summaries.html" else build_toc(body)
        page = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{htmlmod.escape(title)} — A Wiltshire Weather Archive</title>
{meta}
<style>{DOC_CSS}</style>
</head>
<body{body_class} id="top">
<header class="hero">
  <div class="hero-inner">
  {back}
  <h1>{htmlmod.escape(title)}</h1>
  {page_nav(dest)}
  </div>
</header>
<main class="doc">
{toc}{year_nav}{body}
</main>
<footer>
  <div class="foot-inner">
  <p>{back}</p>
  <p>Compiled by {htmlmod.escape(AUTHOR)}.</p>
  </div>
</footer>
{LIGHTBOX_HTML}
</body>
</html>
"""
        page = tidy_text(add_blank_targets(page))
        out_fp = os.path.join(docs_dir, dest)
        with open(out_fp, "w", encoding="utf-8") as f:
            f.write(page)
        print(f"  wrote {out_fp} ({os.path.getsize(out_fp):,} bytes)")
