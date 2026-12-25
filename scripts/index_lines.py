"""Draft the index (PDF 338-340, pp. 314-316) as proofreading/index-draft.md: one entry or subentry to a line.

The index is in two columns (the vote reads the left, then the right). Each printed line's left edge in its column
(proofreading/geometry.tsv) says what it is: flush (about 252 px, or 975 in the right column) a new entry, indented about 43 px a subentry ("- "), about 86 px the turnover of the line before.
"""
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import text  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PAGES = (338, 339, 340)


def main():
    pages = text.load()
    geo = {}
    for r in list(csv.reader(open(ROOT / "proofreading" / "geometry.tsv"), delimiter="\t"))[1:]:
        geo[(int(r[0]), int(r[1]))] = int(r[2])
    out = []
    for p in PAGES:
        # a list of pages, not a number in thousands (text.numbers joins 70, 110): the index has no such numbers
        lines = [re.sub(r"(?<=\d),(?=\d{3}\b)", ", ", l) for l in pages[p].split("\n")]
        xs = [x for (q, _), x in geo.items() if q == p]
        lefts = sorted(xs)[len(xs) // 10], sorted(x for x in xs if x > 900)[len(xs) // 20]   # the columns' edges
        out += ["", f"<!-- Page {p} -->", ""]
        for i, line in enumerate(lines):
            if not line.strip():
                continue
            x = geo.get((p, i))
            if x is None:
                sys.exit(f"page {p} line {i}: no geometry: {line!r}")
            d = x - lefts[x > 900]
            if d > 65:                                  # a turnover
                prev = out[-1]
                out[-1] = prev + line if prev.endswith("-") and line[:1].islower() else prev + " " + line
            elif d > 25:
                out.append("- " + line)
            else:
                out.append(line)
    (ROOT / "proofreading" / "index-draft.md").write_text("\n".join(out).strip() + "\n", encoding="utf-8")
    print(f"proofreading/index-draft.md {sum(1 for l in out if l and not l.startswith('<'))} lines")


if __name__ == "__main__":
    main()
