"""The reconciled text, page by page, with the corrections in scripts/proofreading.py applied.

    import text; pages = text.load()      # {PDF page: text, one printed line to a line}
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from proofreading import PROOFREADING, CORRECTIONS_1927  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RECONCILED = ROOT / "proofreading" / "reconciled.md"


THOUSANDS = re.compile(r"(?<![\d.])(?<!\. )(?<!\d, )(\d{1,2}|\d{3}(?=, 000))((?:, \d{3})+)(?![\d-])")
DECIMAL = re.compile(r"(?<![\d.])(\d{1,3})\. (\d{2})(?![\d,-])")


def numbers(t):
    """The readings set a space after the comma of a number in thousands (1, 132) and after the point of a decimal or
    a time (108. 42, 10. 30): the book sets none. A figure of one digit after a point is a note mark, left alone (the
    few such decimals are in proofreading.py), as are lists of pages (pp. 122, 282)."""
    t = THOUSANDS.sub(lambda m: m.group(1) + m.group(2).replace(", ", ","), t)
    t = DECIMAL.sub(r"\1.\2", t)
    t = re.sub(r"\b(\d{1,3})\. (\d\d)\b(?=[,;])", r"\1.\2", t)        # a time or a decimal: 10. 30, 108. 42
    return re.sub(r"(?<=\d) ?: ?(?=\d)", " : ", t)          # a ratio, set 1 : 6 as the book sets it


CONTRACTION = re.compile(r"(?<=[A-Za-z.])’ (?=(?:s|t|ll|re|ve|d|m|clock)\b)")
ELISION = re.compile(r"\b([dlLDjJnNsScCmMtTO]|[Qq]u|aujourd|[Jj]usqu|[Ll]orsqu|[Pp]uisqu)’ (?=[A-Za-zÀ-ÿ])")
# the readings also take the apostrophe of a French elision for an opening quotation mark, often with a space before
ELISION_OPEN = re.compile(r"\b([dlLDjJnNcC]|[Qq]u) ?‘ ?(?=[A-Za-zÀ-ÿœŒæÆ])")

# a possessive after an initial: the readings set A. ‘s, the book A.’s
INITIAL_S = re.compile(r"\b([A-Z][a-z]?\.) ?[‘’] ?s\b")


def apostrophes(t):
    """The readings set a space after an apostrophe: o’ clock, G.’ s, d’ Arc. The book sets none, after an English
    contraction or a French elision. A closing quotation mark keeps its space."""
    t = CLOCK.sub("o’clock", OER.sub("o’er", t))                    # o ‘clock, ơ ‘clock, ơ’ clock; ơ ‘er
    t = INITIAL_S.sub(r"\1’s", t)                                  # A. ‘s vision: A.’s
    return ELISION_OPEN.sub(r"\1’", ELISION.sub(r"\1’", CONTRACTION.sub("’", t)))


OER = re.compile(r"ơ ?‘er\b")
CLOCK = re.compile(r"[oơ] ?[‘’] ?clock")


ROMAN = re.compile(r"\b[I1](?=[xvi]*[xv])([xvi]+)\b")


def roman(t):
    """The book's case numbers are small roman numerals (case lxxvii); the readings take the l for I or 1."""
    return ROMAN.sub(r"l\1", t)


# Cyrillic letters the readings put for their Latin look-alikes (S. Р., p. м.): the book prints no Cyrillic
CYRILLIC = str.maketrans("АВЕКМНОРСТХаеорсхумı", "ABEKMHOPCTXaeopcxymi")   # and the dotless ı the readings sometimes give


# The reference letters of "Works Quoted" (S.T.D. for Space Time and Deity), which the book sets close and the
# readings spaced (S. T. D.); and i.e., e.g., set close in the book.
LETTERS = ["S.T.D.", "Sp.T.", "M.M.", "C.E.", "I.M.", "M.E.", "P.H.K.", "P.P.R.", "C.P.K.", "P.C.", "L.E.", "H.T.",
           "T.R.", "R.R.", "L.M.", "T.H.N.", "H.E.", "M.T.", "S.R.", "P.L.M.", "E.H.U.", "P.S.L.", "S.L.", "S.H.",
           "P.M.", "P.E.", "A.M.", "P.L.", "M.L.", "E.N.", "I.N.S.", "B.B.", "C.N.", "I.P.", "P.A.S.",
           "S.T.", "N.S."]          # and space-time (S.T.), a journal's New Series (N.S.)
SPACED = re.compile(r"(?<![A-Z]\. )(?<![A-Za-z.])(" + "|".join(
    sorted((re.escape(a).replace(r"\.", r"\.\s?") for a in LETTERS), key=len, reverse=True)) + r")(?![A-Za-z])")


def references(t):
    t = SPACED.sub(lambda m: re.sub(r"\s", "", m.group(1)), t)
    t = re.sub(r"\bi\. ?e\.", "i.e.", t)
    t = re.sub(r"\be\. ?g\.", "e.g.", t)
    t = t.replace("M ‘Dougall", "M‘Dougall").replace("§ §", "§§").replace("P.H.K.§", "P.H.K. §")
    # the book sets the numbers of its sections in small capitals when it refers to them: written here in capitals,
    # as the headings have them (the readings give m for iii: xxxm, vm)
    roman = lambda r: r.replace("m", "iii").upper()      # noqa: E731
    t = re.sub(r"(§§? )([ivxlm]+)(?=[.,)])", lambda m: m.group(1) + roman(m.group(2)), t)
    t = re.sub(r"(§§ [IVXL]+\.-)([ivxl]+)(?=\.)", lambda m: m.group(1) + m.group(2).upper(), t)
    return t


WORD_FIXES = ROOT / "proofreading" / "word-fixes.tsv"


def word_fixes():
    """Words no reading got right, each checked on the scan: (misreading, word), wherever the misreading stands."""
    out = []
    for row in WORD_FIXES.read_text(encoding="utf-8").splitlines():
        if row.strip() and not row.startswith("#"):
            wrong, right = row.split("\t")
            out.append((re.compile(r"(?<![\w’])" + r"\s+".join(map(re.escape, wrong.split())) + r"(?![\w’])"), right))
    return out


def load():
    pages = {int(n): x for n, x in re.findall(r"<!-- Page (\d+) -->\n\n(.*?)\n\n---\n",
                                               RECONCILED.read_text(encoding="utf-8"), re.S)}
    pages = {p: references(apostrophes(numbers(x.translate(CYRILLIC)))) for p, x in pages.items()}
    for p, old, new in PROOFREADING + CORRECTIONS_1927:
        n = pages.get(p, "").count(old)
        if n != 1:
            sys.exit(f"proofreading.py: page {p}: {old!r} found {n} times")
        pages[p] = pages[p].replace(old, new)
    fixes = word_fixes()
    for p in pages:
        for rx, right in fixes:
            pages[p] = rx.sub(right, pages[p])
    for p in pages:
        pages[p] = pages[p].replace("‘‘", "“")       # the book's opening double quote, which every reading split
    return pages
