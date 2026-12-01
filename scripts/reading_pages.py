"""Render the archive's reading documents as HTML pages under docs/."""
import html as htmlmod
import os
import re

from md_to_html import md_to_html

DOC_CSS = """
  :root {
    --bg: #faf8f4;
    --surface: #ffffff;
    --ink: #1b2430;
    --muted: #5a6577;
    --border: #e2dcd2;
    --navy: #1b4965;
    --amber: #ca6702;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    line-height: 1.55;
  }
  header.hero {
    background: linear-gradient(135deg, #16384f 0%, #1b4965 55%, #245f73 100%);
    color: #fff;
    padding: 1.15rem 1.5rem 1.25rem;
    border-bottom: 4px solid var(--amber);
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
    max-width: 46rem;
  }
  main.doc {
    max-width: 46rem;
    margin: 0 auto;
    padding: 1.4rem 1.25rem 3rem;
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
    scroll-margin-top: 0.8rem;
  }
  main.doc h3 { font-size: 1.12rem; margin-top: 1.2rem; }
  main.doc p, main.doc li { font-size: 1.02rem; }
  main.doc a { color: var(--navy); }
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
  }
  main.doc pre {
    overflow-x: auto;
    background: #efeae2;
    padding: 0.8rem 1rem;
    border-radius: 6px;
    font-size: 0.82rem;
  }
  main.doc pre code { background: none; padding: 0; }
  .table-wrap { overflow-x: auto; margin: 1rem 0; -webkit-overflow-scrolling: touch; }
  table.data { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
  table.data th, table.data td { padding: 0.45rem 0.6rem; border-bottom: 1px solid var(--border); text-align: left; vertical-align: top; }
  table.data th { background: #f5f2ec; color: var(--navy); font-weight: 700; }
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
  footer {
    text-align: center;
    color: var(--muted);
    font-size: 0.85rem;
    padding: 1.4rem 1rem 2.2rem;
    border-top: 1px solid var(--border);
  }
  footer a.back { color: var(--navy); font-weight: 600; text-decoration: none; }
  footer a.back:hover { text-decoration: underline; }
  @media (max-width: 600px) {
    header.hero { padding: 1rem 1.1rem 1.1rem; }
    main.doc { padding: 1.1rem 1.05rem 2.4rem; }
    main.doc p, main.doc li { font-size: 1rem; }
  }
"""


RAW = "https://raw.githubusercontent.com/TimDaw37/marlborough-weather/main/"
BLOB = "https://github.com/TimDaw37/marlborough-weather/blob/main/"
IMG_EXT = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp")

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
            return RAW + inner + frag, ""
        return rel + frag, ' target="_blank" rel="noopener"'
    if rel.startswith("http://") or rel.startswith("https://"):
        return rel + frag, ' target="_blank" rel="noopener"'
    if not rel.startswith(("mailto:", "#")):
        if _is_image(rel):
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


def write_reading_pages(base, site_html, site_titles, wan_years, gh):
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
        year_nav = ""
        if dest == "wanhm-summaries.html" and wan_years:
            links = "".join(f'<a href="#y{w["year"]}">{w["year"]}</a>' for w in wan_years)
            year_nav = f'<nav class="year-jump" aria-label="Jump to year">{links}</nav>\n'
        page = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{htmlmod.escape(title)} — A Wiltshire Weather Archive</title>
<style>{DOC_CSS}</style>
</head>
<body>
<header class="hero">
  {back}
  <h1>{htmlmod.escape(title)}</h1>
</header>
<main class="doc">
{year_nav}{body}
</main>
<footer>
  <p>{back}</p>
</footer>
</body>
</html>
"""
        page = add_blank_targets(page)
        out_fp = os.path.join(docs_dir, dest)
        with open(out_fp, "w", encoding="utf-8") as f:
            f.write(page)
        print(f"  wrote {out_fp} ({os.path.getsize(out_fp):,} bytes)")
