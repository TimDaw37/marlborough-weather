"""Minimal Markdown-to-HTML used by the site-page builder. No extra dependency."""
from __future__ import annotations
import html
import re
from urllib.parse import urlparse


def inline_md(text: str) -> str:
    """Escape and render inline markdown. Placeholders protect HTML we insert."""
    parts: list[str] = []

    def stash(s: str) -> str:
        parts.append(s)
        return f"\x00{len(parts)-1}\x00"

    def unstash(s: str) -> str:
        return re.sub(r"\x00(\d+)\x00", lambda m: parts[int(m.group(1))], s)

    # images then links
    def img_sub(m):
        alt, url = m.group(1), m.group(2)
        return stash(
            f'<img src="{html.escape(url, quote=True)}" alt="{html.escape(alt, quote=True)}">'
        )

    def link_sub(m):
        label, url = m.group(1), m.group(2)
        return stash(f"@@LINK@@{url}@@{label}@@")

    text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", img_sub, text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link_sub, text)
    # inline code
    def code_sub(m):
        return stash(f"<code>{html.escape(m.group(1))}</code>")
    text = re.sub(r"`([^`]+)`", code_sub, text)
    text = html.escape(text)
    # restore placeholders that were escaped? stash used \x00 which escape leaves alone.
    # but @@LINK@@ urls may have been escaped if they were after escape - they're stashed before escape.
    # bold / italic on remaining text (already escaped, so * is literal)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", text)
    text = unstash(text)
    return text


def finish_links(html_text: str, rewrite) -> str:
    """Replace @@LINK@@url@@label@@ and add target on externals."""

    def one(m):
        url, label = m.group(1), m.group(2)
        url, extra = rewrite(url)
        inner = inline_md(label) if "@@LINK@@" not in label else html.escape(label)
        # label already may contain markup if we passed through inline_md later —
        # here label is raw markdown
        return f'<a href="{html.escape(url, quote=True)}"{extra}>{inline_label(label)}</a>'

    # We cannot call inline_md on label again if it has no links — use a small path
    def one2(m):
        url, label = m.group(1), m.group(2)
        url, extra = rewrite(url)
        return f'<a href="{html.escape(url, quote=True)}"{extra}>{inline_label(label)}</a>'

    def inline_label(label: str) -> str:
        # escape + emphasis + code, no nested links
        def code_sub(m):
            return f"<code>{html.escape(m.group(1))}</code>"
        label = re.sub(r"`([^`]+)`", lambda m: f"\x00CODE{html.escape(m.group(1))}\x00", label)
        label = html.escape(label)
        label = re.sub(r"\x00CODE(.+?)\x00", r"<code>\1</code>", label)
        label = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", label)
        label = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", label)
        return label

    return re.sub(r"@@LINK@@(.*?)@@(.*?)@@", one2, html_text)


# Actually I'll implement a cleaner md_to_html below without the stash-link confusion.

def heading_id(title: str) -> str:
    t = title.strip()
    if re.fullmatch(r"\d{4}", t):
        return f"y{t}"
    slug = re.sub(r"[^a-z0-9]+", "-", t.lower())
    slug = slug.strip("-")
    return slug or "section"


def md_to_html(src: str, rewrite=None) -> str:
    if rewrite is None:
        rewrite = lambda u: (u, "")
    src = src.replace("\r\n", "\n").replace("\r", "\n")
    lines = src.split("\n")
    out: list[str] = []
    i = 0
    n = len(lines)
    para: list[str] = []
    in_ul = in_ol = False
    fence = False
    fence_buf: list[str] = []

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    def flush_para():
        nonlocal para
        if para:
            out.append("<p>" + inline_and_links(" ".join(para).strip()) + "</p>")
            para = []

    def inline_and_links(text: str) -> str:
        # images
        def img_sub(m):
            return f'<img src="{html.escape(m.group(2), quote=True)}" alt="{html.escape(m.group(1), quote=True)}">'

        pieces = []
        buf = text

        # split out links and images first
        pattern = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)|\[([^\]]+)\]\(([^)]+)\)|`([^`]+)`")
        pos = 0
        built = []
        for m in pattern.finditer(buf):
            built.append(_emph(html.escape(buf[pos:m.start()])))
            if m.group(0).startswith("!["):
                url, _extra = rewrite(m.group(2))
                built.append(
                    f'<img src="{html.escape(url, quote=True)}" alt="{html.escape(m.group(1), quote=True)}">'
                )
            elif m.group(0).startswith("["):
                url, extra = rewrite(m.group(4))
                lab = _emph(html.escape(m.group(3)))
                built.append(f'<a href="{html.escape(url, quote=True)}"{extra}>{lab}</a>')
            else:
                built.append(f"<code>{html.escape(m.group(5))}</code>")
            pos = m.end()
        built.append(_emph(html.escape(buf[pos:])))
        return "".join(built)

    def _emph(s: str) -> str:
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", s)
        return s

    def is_table_row(line: str) -> bool:
        return bool(line.strip()) and line.strip().startswith("|") and line.strip().endswith("|")

    def is_table_sep(line: str) -> bool:
        s = line.strip()
        return bool(re.match(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?$", s))

    def parse_row(line: str) -> list[str]:
        s = line.strip()
        if s.startswith("|"):
            s = s[1:]
        if s.endswith("|"):
            s = s[:-1]
        return [c.strip() for c in s.split("|")]

    while i < n:
        line = lines[i]
        if fence:
            if line.strip().startswith("```"):
                out.append("<pre><code>" + html.escape("\n".join(fence_buf)) + "</code></pre>")
                fence_buf = []
                fence = False
            else:
                fence_buf.append(line)
            i += 1
            continue
        if line.strip().startswith("```"):
            flush_para()
            close_lists()
            fence = True
            fence_buf = []
            i += 1
            continue
        # table
        if is_table_row(line) and i + 1 < n and is_table_sep(lines[i + 1]):
            flush_para()
            close_lists()
            headers = parse_row(line)
            i += 2
            rows = []
            while i < n and is_table_row(lines[i]) and not is_table_sep(lines[i]):
                rows.append(parse_row(lines[i]))
                i += 1
            thead = "<thead><tr>" + "".join(f"<th>{inline_and_links(h)}</th>" for h in headers) + "</tr></thead>"
            body_rows = []
            for row in rows:
                # pad
                while len(row) < len(headers):
                    row.append("")
                body_rows.append("<tr>" + "".join(f"<td>{inline_and_links(c)}</td>" for c in row[:len(headers)]) + "</tr>")
            out.append('<div class="table-wrap"><table class="data">' + thead + "<tbody>" + "".join(body_rows) + "</tbody></table></div>")
            continue
        if re.match(r"^---+\s*$", line.strip()) or re.match(r"^\*\*\*+\s*$", line.strip()):
            flush_para()
            close_lists()
            out.append("<hr>")
            i += 1
            continue
        hm = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if hm:
            flush_para()
            close_lists()
            level = len(hm.group(1))
            title = hm.group(2).strip()
            hid = heading_id(re.sub(r"[#*]+$", "", title).strip())
            out.append(f"<h{level} id=\"{html.escape(hid, quote=True)}\">{inline_and_links(title)}</h{level}>")
            i += 1
            continue
        if re.match(r"^>\s?", line):
            flush_para()
            close_lists()
            chunks = []
            while i < n and re.match(r"^>\s?", lines[i]):
                chunks.append(re.sub(r"^>\s?", "", lines[i]))
                i += 1
            out.append("<blockquote>" + inline_and_links(" ".join(chunks).strip()) + "</blockquote>")
            continue
        um = re.match(r"^(\s*)([-*+])\s+(.+)$", line)
        om = re.match(r"^(\s*)(\d+)\.\s+(.+)$", line)
        if um and not line.strip().startswith("**"):  # ** is bold para, not a list
            # careful: "* text" is a list; "** text" at start might be bold paragraph
            if line.lstrip().startswith("**") and not line.lstrip().startswith("** "):
                pass
            else:
                flush_para()
                if in_ol:
                    close_lists()
                if not in_ul:
                    out.append("<ul>")
                    in_ul = True
                out.append("<li>" + inline_and_links(um.group(3)) + "</li>")
                i += 1
                continue
        if om:
            flush_para()
            if in_ul:
                close_lists()
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append("<li>" + inline_and_links(om.group(3)) + "</li>")
            i += 1
            continue
        if not line.strip():
            flush_para()
            close_lists()
            i += 1
            continue
        # ordinary text
        close_lists()
        para.append(line.strip())
        i += 1
    flush_para()
    close_lists()
    if fence:
        out.append("<pre><code>" + html.escape("\n".join(fence_buf)) + "</code></pre>")
    return "\n".join(out)
