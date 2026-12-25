#!/usr/bin/env python3
"""Build the Anamnesis Edition EPUB of *Life, Mind, and Spirit* (C. Lloyd Morgan; the second course of his Gifford
Lectures, delivered in the University of St Andrews in 1923; Williams and Norgate, London, 1926).

    python3 scripts/build_epub.py      # writes build/Life, Mind, and Spirit.epub

Sources, all made from free readings of the scan and settled on the scan itself:
  proofreading/text-final.md      the text, page by page (scripts/layout.py, notes.py, find_italics.py); its markup is
                                  described in scripts/layout.py
  proofreading/publications.md    the List of Publications referred to in the Preface, entry by entry
  proofreading/index.md           the index, entry by entry
  proofreading/about.html         the note on the text
  artwork/figure-N.jpg            the four diagrams, cut from the scan (scripts/figures.py)

Page numbers: the `<!-- Page N -->` markers are pages of the scan PDF. The printed page is N - 24 from the first
lecture (scan 25, p. 1) to the end of the index (scan 340, p. 316); the half-title to the Contents (scans 5-24) are
pp. i-xx.

What the edition adds: the book's references to its numbered sections (cf. § 34) link to those sections; the
Contents lists each lecture's sections, linked; the index's page numbers link to their pages.
"""
import html
import re
import sys
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figures  # noqa: E402
import layout  # noqa: E402
import text as page_text  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "proofreading" / "text-final.md"
PUBLICATIONS = ROOT / "proofreading" / "publications.md"
INDEX_MD = ROOT / "proofreading" / "index.md"
ABOUT = ROOT / "proofreading" / "about.html"
COVER = ROOT / "artwork" / "cover.jpg"
CSS = Path(__file__).resolve().parent / "book.css"
TITLE = "Life, Mind, and Spirit"
OUT = ROOT / "build" / f"{TITLE}.epub"
BOOK_ID = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "reader-edition/life-mind-and-spirit/1926"))

# The Anamnesis Edition: its number (raise it for each release) and who prepared it
EDITION, EDITION_YEAR, EDITOR = "1.0", "2026", "Daniel Stout II"
REPO = "https://github.com/djstout/life-mind-and-spirit"
SCAN = "https://archive.org/details/lifemindspirit0000unse"

ROMAN = ["", "i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii", "xiii", "xiv", "xv", "xvi",
         "xvii", "xviii", "xix", "xx"]
LAST = 340                              # the last page of the index
FIGURES = ROOT / "artwork"


def page_label(pdf):
    if 5 <= pdf <= 24:
        return ROMAN[pdf - 4]
    if 25 <= pdf <= LAST:
        return str(pdf - 24)
    return None


def roman_value(r):
    v = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    return sum(-v[a] if i + 1 < len(r) and v[a] < v[r[i + 1]] else v[a] for i, a in enumerate(r))


# ---------------------------------------------------------------------------------------------------------------
# The figures
# ---------------------------------------------------------------------------------------------------------------

COLUMN = 1405          # the text's width on the scan, in pixels: a figure is set at its printed share of it
FIGURE_ALT = {
    "1": "Diagram: a, a line to A; from A a vertical line down to C, and a line from C to the word rejection",
    "2": "Diagram: a′, a line to A′, and c′, a line to C′, one above the other, joined by a double vertical line; a "
         "brace beside them leads to the words seizing and swallowing",
    "3": "Diagram: G, a line to the word salivation; from G a vertical line down to Au, with au and a line to Au",
    "4": "Diagram of the three vessels, iii, v and viii, from the start, o, o, 8, through six steps, (1) 0, 5, 3; "
         "(2) 3, 2, 3; (3) 0, 2, 6; (4) 2, 0, 6; (5) 2, 5, 1; (6) 3, 4, 1; to the end, 0, 4, 4, with slanting "
         "lines showing each pouring",
}


def figure_width(img):
    """An image's width as a share of the text's, as printed."""
    kind, boxes, turns, _ = figures.FIGURES[img]
    w = sum(b[2] - b[0] for _, b in boxes)
    return min(100, round(100 * w / COLUMN))


# ---------------------------------------------------------------------------------------------------------------
# Typesetting
# ---------------------------------------------------------------------------------------------------------------

PB_OPEN, PB_CLOSE = "\x03", "\x04"
NBSP = "\u00a0"
SECTION_FILE = {}      # a section's number -> the file and id of its heading
SECTION_PAGE = {}      # a section's number -> its printed page


def pb(label):
    return (f'<span class="pb" id="p{label}" epub:type="pagebreak" role="doc-pagebreak" '
            f'aria-label="Page {label}" title="Page {label}"></span>')


def small_caps(s):
    """Words the book sets in capitals as small capitals; not roman numerals (XLVII)."""
    def sc(m):
        w = m.group(0)
        if re.fullmatch(r"[IVXLC]+", w):
            return w
        return f'<span class="sc">{w[0] + w[1:].lower()}</span>'
    return re.sub(r"(?<![\w&;.])[A-Z][A-Z’]*[A-Z](?![\w’.])", sc, s)


def link_sections(s):
    """The book's references to its own sections, numbered through the book: (cf. § 34), (cf. §§ 38, 39). Not
    those to the sections of Emergent Evolution (E. E., § III)."""
    def link(m):
        before = re.sub(r"<[^>]*>", "", s[max(0, m.start() - 20):m.start()])
        if re.search(r"E\. ?E\.,? $", before) or m.group(2) not in SECTION_FILE:
            return m.group(0)
        f, hid = SECTION_FILE[m.group(2)]
        return f'{m.group(1)}<a class="sec-link" href="{f}#{hid}">{m.group(2)}</a>'
    s = re.sub(r"(?<!§)(§ )(\d{1,2})(?![\d.])", link, s)

    def pair(m):                                       # (cf. §§ 38, 39)
        return m.group(1) + ", ".join(f'<a class="sec-link" href="{SECTION_FILE[n][0]}#{SECTION_FILE[n][1]}">{n}</a>'
                                      for n in m.group(2).split(", "))
    return re.sub(r"(§§ )(\d{1,2}(?:, \d{1,2})+)", pair, s)


def typeset(s, links=True):
    """Escape, then italics (*...*), capitals, the links, page markers."""
    if s.count("*") % 2:
        sys.exit(f"unbalanced italics: {s[:120]!r}")
    s = html.escape(s, quote=False)
    s = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", s)
    s = small_caps(s)
    if links:
        s = link_sections(s)
    s = s.replace(". . .", f".{NBSP}.{NBSP}.")
    s = re.sub(r"[ \t]{2,}", " ", s).strip()
    s = re.sub(PB_OPEN + r"([^" + PB_CLOSE + r"]+)" + PB_CLOSE, lambda m: pb(m.group(1)), s)
    return s


def plain(s):
    """A heading for the contents and the tab: no marks or asterisks."""
    return re.sub(PB_OPEN + "[^" + PB_CLOSE + "]*" + PB_CLOSE, "", s).replace("*", "")


# ---------------------------------------------------------------------------------------------------------------
# The text: sections and their blocks
# ---------------------------------------------------------------------------------------------------------------

class Section:
    def __init__(self, kind, first, title, file, kicker=None):
        self.kind, self.first, self.title, self.file, self.kicker = kind, first, title, file, kicker
        self.marks = ""
        self.blocks = []          # [kind, ...]
        self.heads = []           # (numeral, title, id) of its numbered sections


def load_pages():
    t = TEXT.read_text(encoding="utf-8")
    return {int(n): [x for x in b.split("\n") if x.strip()]
            for n, b in re.findall(r"<!-- Page (\d+) -->\n(.*?)(?=<!-- Page |\Z)", t, re.S)}


def sections_from_text(pages, words):
    """The Preface (pp. vii-xiv), then the lectures. Pages xv-xx (the List of Publications, the Contents and their
    blanks) are made apart, so their markers are not placed here."""
    secs = []
    sec = None
    pending = []                  # page labels not yet placed

    def mark():
        nonlocal pending
        s = "".join(f"{PB_OPEN}{l}{PB_CLOSE}" for l in pending)
        pending = []
        return s

    def new(s):
        nonlocal sec
        sec = s
        sec.marks = mark()
        secs.append(sec)

    def last_text_block(kinds):
        for b in reversed(sec.blocks):
            if b[0] in kinds:
                return b
            if b[0] != "figure":
                return None
        return None

    for pdf in sorted(pages):
        label = page_label(pdf)
        pending.append(label)
        for line in pages[pdf]:
            if line == "# Preface":
                new(Section("front", pdf, "Preface", "preface.xhtml"))
                continue
            m = re.match(r"## Lecture ([IVX]+): (.+)", line)
            if m:
                new(Section("lecture", pdf, m.group(2), f"lecture{roman_value(m.group(1)):02d}.xhtml",
                            f"Lecture {m.group(1)}"))
                continue
            m = re.match(r"### § (\d+)\. (.+)", line)
            if m:
                hid = f"s{m.group(1)}"
                title = m.group(2).replace("*", "")
                SECTION_FILE[m.group(1)] = (sec.file, hid)
                SECTION_PAGE[m.group(1)] = page_label(pdf)
                sec.heads.append((m.group(1), title, hid))
                sec.blocks.append(["section", mark(), m.group(1), title, hid])
                continue
            m = re.match(r"#### (.+)", line)
            if m:
                sec.blocks.append(["h3", mark() + m.group(1).replace("*", "")])
                continue
            m = re.match(r"\{figure (\d+)\}", line)
            if m:
                sec.blocks.append(["figure", mark(), m.group(1)])
                continue
            m = re.match(r"\{formula\} (.+)", line)
            if m:
                sec.blocks.append(["formula", mark() + m.group(1)])
                continue
            m = re.match(r"\{(th|tr)\} (.*)", line)
            if m:
                cells = [c.strip() for c in m.group(2).split("|")]
                cells[0] = mark() + cells[0]
                if sec.blocks and sec.blocks[-1][0] == "table":
                    sec.blocks[-1][1].append((m.group(1), cells))
                else:
                    sec.blocks.append(["table", [(m.group(1), cells)]])
                continue
            m = re.match(r"\{signature\} (.+)", line)
            if m:
                if sec.blocks and sec.blocks[-1][0] == "signature":
                    sec.blocks[-1][1].append(mark() + m.group(1))
                else:
                    sec.blocks.append(["signature", [mark() + m.group(1)]])
                continue
            m = re.match(r"\{item\} (.+)", line)
            if m:
                sec.blocks.append(["item", mark() + m.group(1)])
                continue
            if line.startswith("| "):
                if sec.blocks and sec.blocks[-1][0] == "poem":
                    sec.blocks[-1][1].append(mark() + line[2:])
                else:
                    sec.blocks.append(["poem", [mark() + line[2:]]])
                continue
            small = line.startswith("> ")
            if small:
                line = line[2:]
            if line.startswith("+ "):
                prev = last_text_block(("small",) if small else ("p", "item"))
                if prev is None:
                    sys.exit(f"page {pdf}: a line carries on, but nothing is open: {line[:60]!r}")
                rest = line[2:]
                joined = layout.join_lines(prev[1], rest, words)
                cut = len(joined) - len(rest)
                if joined.endswith(rest) and prev[1].endswith("-") and cut == len(prev[1]) - 1:
                    cut += re.match(r"[^\s]*", rest).end()          # after the word the page broke
                prev[1] = joined[:cut] + mark() + joined[cut:]
                continue
            if re.match(r"[{#\[]", line):
                sys.exit(f"page {pdf}: markup not understood: {line[:60]!r}")
            sec.blocks.append(["small" if small else "p", mark() + line])
    if pending:
        sys.exit(f"page markers with nowhere to go: {pending}")
    return secs


# ---------------------------------------------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------------------------------------------

def page_doc(title, body):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>{html.escape(title)}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
{body}
</body>
</html>
"""


def header(h, kicker=None, marks=""):
    out = '<div class="chapter-header">'
    if kicker:
        out += f'<p class="chapter-kicker">{marks}{kicker}</p>'
    out += f'<h1 class="chapter-title">{"" if kicker else marks}{h}</h1>'
    return out + '<p class="chapter-fleuron" aria-hidden="true">❦</p></div>'


def figure_html(marks, fid):
    with Image.open(FIGURES / f"figure-{fid}.jpg") as im:
        w, h = im.size
    return (f'<div class="figure">{typeset(marks)}<p class="figure-img"><img src="images/figure-{fid}.jpg" '
            f'width="{w}" height="{h}" style="width: {figure_width(fid)}%" '
            f'alt="{html.escape(FIGURE_ALT[fid])}"/></p></div>')


def table_html(rows):
    head = [cells for kind, cells in rows if kind == "th"]
    body = [cells for kind, cells in rows if kind == "tr"]
    out = '<div class="table-wrap"><table class="book-table">'
    if head:
        out += "<thead>" + "".join("<tr>" + "".join(f"<th>{typeset(c)}</th>" for c in r) + "</tr>"
                                   for r in head) + "</thead>"
    out += "<tbody>" + "".join("<tr>" + "".join(f"<td>{typeset(c)}</td>" for c in r) + "</tr>"
                               for r in body) + "</tbody>"
    return out + "</table></div>"


def body_html(sec):
    out = []
    after = "heading"
    for b in sec.blocks:
        kind = b[0]
        if kind == "section":
            out.append(f'<h2 class="section-heading" id="{b[4]}">{typeset(b[1])}§ {b[2]}. '
                       f'<i>{typeset(b[3], links=False)}</i></h2>')
        elif kind == "h3":
            out.append(f'<h3 class="subheading">{typeset(b[1])}</h3>')
        elif kind == "p":
            bare = re.sub(PB_OPEN + "[^" + PB_CLOSE + "]*" + PB_CLOSE, "", b[1])
            if after == "heading":
                cls = ' class="first"'
            elif after == "display" and re.match(r"[a-z]", bare):
                cls = ' class="cont"'
            else:
                cls = ""
            out.append(f"<p{cls}>{typeset(b[1])}</p>")
        elif kind == "item":
            out.append(f'<p class="list-item">{typeset(b[1])}</p>')
        elif kind == "small":
            out.append(f'<p class="small-print">{typeset(b[1])}</p>')
        elif kind == "figure":
            out.append(figure_html(b[1], b[2]))
        elif kind == "formula":
            out.append(f'<p class="formula">{typeset(b[1])}</p>')
        elif kind == "table":
            out.append(table_html(b[1]))
        elif kind == "poem":
            out.append('<div class="poem">' + "".join(f'<p class="line">{typeset(l)}</p>' for l in b[1]) + "</div>")
        elif kind == "signature":
            out.append('<div class="signature">' + "".join(f"<p>{typeset(l)}</p>" for l in b[1]) + "</div>")
        if kind in ("section", "h3"):
            after = "heading"
        elif kind in ("formula", "table", "poem", "figure"):
            after = "display"
        else:
            after = "text"
    return out


def doc_title(sec):
    return f"{sec.kicker}: {plain(sec.title)}" if sec.kicker else plain(sec.title)


def section_doc(sec):
    head = header(typeset(sec.title, links=False), sec.kicker, typeset(sec.marks))
    return page_doc(doc_title(sec), head + "\n".join(body_html(sec)))


def publications_doc():
    """The List of Publications referred to on p. xiv, as printed."""
    rows = [f'<p class="work">{typeset(line, links=False)}</p>'
            for line in PUBLICATIONS.read_text(encoding="utf-8").splitlines() if line.strip() and not line.startswith("%")]
    head = header("List of Publications", marks=pb("xv") + pb("xvi"))
    return page_doc("List of Publications", head + '<p class="readers-note first">Referred to on p. xiv.</p>\n' +
                    "\n".join(rows))


def index_doc(page_file):
    """The index as printed, each page number linked to its page."""
    linked = 0

    def link(m):
        nonlocal linked
        n = m.group(1)
        if n not in page_file:
            sys.exit(f"index: page {n} is not in the book")
        linked += 1
        return f'<a class="idx-link" href="{page_file[n]}#p{n}">{n}</a>'

    rows, letters, letter = [], [], None
    marks = ""
    src = re.sub(r"<!--(?! Page \d+ -->).*?-->", "", INDEX_MD.read_text(encoding="utf-8"), flags=re.S)
    for line in src.splitlines():
        m = re.match(r"<!-- Page (\d+) -->", line)
        if m:
            marks += pb(page_label(int(m.group(1))))
            continue
        if not line.strip():
            continue
        sub = line.startswith("- ")
        if sub:
            line = line[2:]
        else:
            c = re.sub(r"^[‘“*]+", "", line)[0].upper()
            if c != letter:
                letter = c
                letters.append(c)
                rows.append(f'<h2 class="idx-letter" id="idx-{c}">{c}</h2>')
        body = typeset(line, links=False)
        body = re.sub(r"(?<=\d)-(?=\d)", "–", body)                       # ranges: 249–252
        body = re.sub(r"(?<![\w.;&#–])(\d{1,3})(?![\w-])", link, body)
        body = re.sub(r"(?<=, )(vii|viii|ix|xi)(?= ff|[,.])",                # the Preface's pages
                      lambda m: f'<a class="idx-link" href="{page_file[m.group(1)]}#p{m.group(1)}">{m.group(1)}</a>',
                      body)
        rows.append(f'<p class="idx-entry{" idx-sub" if sub else ""}">{marks}{body}</p>')
        marks = ""
    out = [header("Index"),
           '<p class="readers-note first">The book’s index. Tap a page number to go to that page.</p>',
           '<p class="az-bar">' + " ".join(f'<a href="#idx-{c}">{c}</a>' for c in letters) + "</p>", *rows]
    return page_doc("Index", "\n".join(out)), linked


def title_page():
    return page_doc(TITLE, f"""<div class="title-page" epub:type="titlepage">
  <p class="edition-tag">{pb("i")}{pb("ii")}{pb("iii")}1926 · Anamnesis Edition</p>
  <h1 class="book-title">Life, Mind, and Spirit</h1>
  <p class="book-subtitle">Being the Second Course of the Gifford Lectures</p>
  <p class="colophon-small">Delivered in the University of St Andrews in the Year 1923, under the general title of
  “Emergent Evolution”</p>
  <hr class="ornament-rule"/>
  <p class="book-by">By</p>
  <p class="book-author">C. Lloyd Morgan, <span class="sc">LL.D., F.R.S.</span></p>
  <p class="colophon-small">London · Williams and Norgate · 1926</p>
  <p class="colophon-small">{pb("iv")}Anamnesis Edition {EDITION} · Prepared by {EDITOR}</p>
</div>""")


def dedication_page():
    return page_doc("Dedication", f'<div class="dedication-page">{pb("v")}{pb("vi")}<p class="centre">To</p><p class="centre">E. C. M.</p></div>')


CONTENTS = [("I", 1), ("II", 31), ("III", 62), ("IV", 94), ("V", 125), ("VI", 156), ("VII", 187), ("VIII", 218),
            ("IX", 250), ("X", 279)]


def contents_page(secs):
    """The Contents as printed: each lecture and its numbered sections with their pages, each linked."""
    lectures = [s for s in secs if s.kind == "lecture"]
    if [s.kicker for s in lectures] != [f"Lecture {n}" for n, _ in CONTENTS] or \
            [page_label(s.first) for s in lectures] != [str(p) for _, p in CONTENTS]:
        sys.exit(f"the lectures are not the Contents: {[(s.kicker, page_label(s.first)) for s in lectures]}")
    rows = ['<ul class="toc-list">',
            '<li><a href="preface.xhtml">Preface</a> <span class="toc-pg">vii</span></li>',
            '<li><a href="publications.xhtml">List of Publications</a> <span class="toc-pg">xv</span></li>']
    marks = {"6": pb("xviii"), "16": pb("xix") + pb("xx")}       # where the printed Contents turns its pages
    for s, (n, pg) in zip(lectures, CONTENTS):
        rows.append(f'<li><a href="{s.file}">Lecture {n}. {html.escape(s.title)}</a> '
                    f'<span class="toc-pg">{pg}</span></li>')
        for num, t, hid in s.heads:
            rows.append(f'<li class="toc-l3">{marks.get(num, "")}<a href="{s.file}#{hid}">{num}. '
                        f'{html.escape(t)}</a> <span class="toc-pg">{SECTION_PAGE[num]}</span></li>')
    rows.append('<li><a href="index.xhtml">Index</a> <span class="toc-pg">314</span></li>')
    rows.append('<li><a href="about.xhtml">About This Edition</a></li></ul>')
    return page_doc("Contents", header("Contents", marks=pb("xvii")) + "\n".join(rows))


def nav_doc(secs, page_targets):
    toc = ['<li><a href="title.xhtml">Title Page</a></li>', '<li><a href="preface.xhtml">Preface</a></li>',
           '<li><a href="publications.xhtml">List of Publications</a></li>',
           '<li><a href="contents.xhtml">Contents</a></li>']
    for s in secs:
        if s.kind == "front":
            continue
        name = html.escape(doc_title(s))
        if s.heads:
            toc.append(f'<li><a href="{s.file}">{name}</a><ol>' + "".join(
                f'<li><a href="{s.file}#{hid}">§ {num}. {html.escape(t)}</a></li>' for num, t, hid in s.heads)
                + "</ol></li>")
        else:
            toc.append(f'<li><a href="{s.file}">{name}</a></li>')
    toc.append('<li><a href="index.xhtml">Index</a></li>')
    toc.append('<li><a href="about.xhtml">About This Edition</a></li>')
    plist = "\n".join(f'<li><a href="{f}#p{l}">{l}</a></li>' for l, f in page_targets)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head><meta charset="UTF-8"/><title>Contents</title><link rel="stylesheet" type="text/css" href="style.css"/></head>
<body>
<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>
{chr(10).join(toc)}
</ol></nav>
<nav epub:type="page-list" id="page-list" hidden="hidden"><h1>Pages</h1><ol>
{plist}
</ol></nav>
<nav epub:type="landmarks" id="landmarks" hidden="hidden"><h1>Landmarks</h1><ol>
<li><a epub:type="titlepage" href="title.xhtml">Title Page</a></li>
<li><a epub:type="toc" href="contents.xhtml">Contents</a></li>
<li><a epub:type="bodymatter" href="lecture01.xhtml">Lecture I</a></li>
<li><a epub:type="index" href="index.xhtml">Index</a></li>
</ol></nav>
</body>
</html>
"""


def edition_credit():
    return (f'<h2 class="section-heading">This Edition</h2>'
            f'<p class="first">Anamnesis Edition {EDITION}, {EDITION_YEAR}. Prepared by {EDITOR}.</p>'
            f'<p>The latest version, the scan it was made from and the scripts that build it are at '
            f'<a href="{REPO}">{REPO.removeprefix("https://")}</a>, where you can also report a mistake.</p>')


def about_page():
    body = ABOUT.read_text(encoding="utf-8") if ABOUT.exists() else ""
    return page_doc("About This Edition", header("About This Edition") + body + edition_credit())


def opf(files, images):
    modified = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
             '<item id="css" href="style.css" media-type="text/css"/>']
    for f in files:
        items.append(f'<item id="x-{Path(f).stem}" href="{f}" media-type="application/xhtml+xml"/>')
    for img in images:
        props = ' properties="cover-image"' if img == "cover.jpg" else ""
        items.append(f'<item id="img-{Path(img).stem}" href="images/{img}" media-type="image/jpeg"{props}/>')
    spine = "\n".join(f'<itemref idref="x-{Path(f).stem}"/>' for f in files)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="en">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">{BOOK_ID}</dc:identifier>
<dc:title>{TITLE}</dc:title>
<dc:creator id="author">C. Lloyd Morgan</dc:creator>
<dc:contributor id="editor">{EDITOR}</dc:contributor>
<meta refines="#editor" property="role" scheme="marc:relators">edt</meta>
<dc:language>en</dc:language>
<dc:date>1926</dc:date>
<dc:publisher>Anamnesis Edition</dc:publisher>
<dc:description>The second course of C. Lloyd Morgan's Gifford Lectures (1923), carrying the emergent evolution of his first course on from life and mind to spirit: behaviour, pleasure and pain, fore-plans of action, thought, the self and others, and at the last a Divine Purpose of which the whole advance is the manifestation. The first edition (Williams and Norgate, London, 1926), rebuilt from a scan, keeping its page numbers, diagrams and index, with its section references linked.</dc:description>
<dc:source>{SCAN}</dc:source>
<meta property="dcterms:modified">{modified}</meta>
<meta property="schema:accessMode">textual</meta>
<meta property="schema:accessMode">visual</meta>
<meta property="schema:accessModeSufficient">textual</meta>
<meta property="schema:accessibilityFeature">structuralNavigation</meta>
<meta property="schema:accessibilityFeature">printPageNumbers</meta>
<meta property="schema:accessibilityFeature">alternativeText</meta>
<meta property="schema:accessibilityFeature">tableOfContents</meta>
<meta property="schema:accessibilityHazard">none</meta>
<meta property="schema:accessibilitySummary">Headings, the printed page numbers, linked cross-references, and a text description of each figure.</meta>
<meta property="pageBreakSource">Life, Mind, and Spirit, Williams and Norgate, London, 1926</meta>
</metadata>
<manifest>
{chr(10).join(items)}
</manifest>
<spine>
{spine}
</spine>
</package>
"""


def main():
    raw = page_text.load()
    words = layout.unbroken_words(raw)
    secs = sections_from_text(load_pages(), words)

    docs = {}
    with Image.open(COVER) as im:
        cw, ch = im.size
    docs["cover.xhtml"] = page_doc("Cover", f'<div class="cover"><img src="images/cover.jpg" alt="Cover" '
                                   f'width="{cw}" height="{ch}"/></div>')
    docs["title.xhtml"] = title_page()
    docs["dedication.xhtml"] = dedication_page()
    for s in secs:                      # the Preface comes before the Contents, as printed
        if s.kind == "front":
            docs[s.file] = section_doc(s)
    docs["publications.xhtml"] = publications_doc()
    docs["contents.xhtml"] = contents_page(secs)
    for s in secs:
        if s.kind != "front":
            docs[s.file] = section_doc(s)
    page_file = {}
    for f, x in docs.items():
        for l in re.findall(r'<span class="pb" id="p([^"]+)"', x):
            page_file[l] = f
    docs["index.xhtml"], nlinks = index_doc(page_file)
    docs["about.xhtml"] = about_page()

    page_targets = []
    for f, x in docs.items():
        page_targets += [(l, f) for l in re.findall(r'<span class="pb" id="p([^"]+)"', x)]
    order = {l: i for i, l in enumerate([*ROMAN[1:], *map(str, range(1, LAST - 23))])}
    page_targets.sort(key=lambda t: order[t[0]])
    labels = [l for l, _ in page_targets]
    if len(set(labels)) != len(labels):
        sys.exit(f"page markers in the book twice: {sorted({l for l in labels if labels.count(l) > 1}, key=order.get)}")
    lost = [page_label(p) for p in range(5, LAST + 1) if page_label(p) not in set(labels)]
    if lost:
        sys.exit(f"pages with no marker: {lost}")
    alltext = "".join(docs.values())
    nsec = alltext.count('class="sec-link"')

    files = list(docs)
    images = ["cover.jpg"] + [f"figure-{i}.jpg" for i in FIGURE_ALT]
    OUT.parent.mkdir(exist_ok=True)
    tmp = OUT.with_suffix(".tmp.epub")
    with zipfile.ZipFile(tmp, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/package.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>
""", compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/package.opf", opf(files, images), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", nav_doc(secs, page_targets), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/style.css", CSS.read_text(encoding="utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        for f, d in docs.items():
            z.writestr(f"OEBPS/{f}", d, compress_type=zipfile.ZIP_DEFLATED)
        for img in images:
            src = COVER if img == "cover.jpg" else FIGURES / img
            z.write(src, f"OEBPS/images/{img}", compress_type=zipfile.ZIP_STORED)
    tmp.replace(OUT)
    print(f"Built {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e6:.1f} MB): {len(secs)} sections, "
          f"{len(page_targets)} page markers, {nlinks} index links, "
          f"{nsec} section links")


if __name__ == "__main__":
    main()
