<p align="center">
  <img src="artwork/cover.jpg" alt="Cover of the Anamnesis Edition: Life, Mind, and Spirit, by C. Lloyd Morgan, 1926" width="260">
</p>

<h1 align="center">Life, Mind, and Spirit</h1>

<p align="center">
  <em>Being the second course of the Gifford Lectures delivered in the University of St Andrews in the year 1923, by
  C. Lloyd Morgan · Williams and Norgate, London, 1926</em><br>
  An Anamnesis Edition for phones, e-readers and print
</p>

<p align="center">
  <a href="https://github.com/djstout/life-mind-and-spirit/releases/latest/download/Life.Mind.and.Spirit.epub"><b>Anamnesis Edition EPUB</b></a> ·
  <a href="https://github.com/djstout/life-mind-and-spirit/releases/latest/download/Life.Mind.and.Spirit.pdf"><b>Anamnesis Edition PDF</b></a> ·
  <a href="https://github.com/djstout/life-mind-and-spirit/releases/latest/download/Life.Mind.and.Spirit.mobi"><b>Kindle MOBI</b></a><br>
  <a href="https://archive.org/download/lifemindspirit0000unse/lifemindspirit0000unse.pdf">Original book (PDF)</a> ·
  <a href="https://github.com/djstout/life-mind-and-spirit/releases">All releases</a>
</p>

---

*Life, Mind, and Spirit* is the sequel to C. Lloyd Morgan's *Emergent Evolution*, the second course of his Gifford
Lectures. The first course traced how life, mind and reflective thought emerge as new levels of relatedness. This one
asks what that means from the inside. It works through behaviour and its guidance, pleasure and pain, the fore-plans
of action, reasoning, and the self of enjoyment and the self for contemplation. It ends with the case that the whole
advance manifests a Divine Purpose, which a naturalistic account can describe but cannot explain. This Anamnesis
Edition rebuilds the first edition from a scan, so you can read it comfortably on a phone or e-reader, or print it.

## Downloads

### The Anamnesis Edition

| File | Description |
|---|---|
| [**EPUB**](https://github.com/djstout/life-mind-and-spirit/releases/latest/download/Life.Mind.and.Spirit.epub) | For a phone, tablet or e-reader: Apple Books, KOReader, Kobo, Moon+ Reader, ReadEra, Thorium and others. This is the edition at its best: every section reference and every page number in the index is a link. |
| [**PDF**](https://github.com/djstout/life-mind-and-spirit/releases/latest/download/Life.Mind.and.Spirit.pdf) | For a computer, or for printing: 264 pages at 6 × 9 inches, with every link working. |
| [**MOBI**](https://github.com/djstout/life-mind-and-spirit/releases/latest/download/Life.Mind.and.Spirit.mobi) | For a Kindle: its web browser downloads this file straight to the Kindle (a Kindle's browser will not download an EPUB). It reads like the EPUB, with the same links and notes. |

### The original book

| File | Description |
|---|---|
| [**PDF**](https://archive.org/download/lifemindspirit0000unse/lifemindspirit0000unse.pdf) | The book as scanned, page by page. Use it to check anything in this edition. |

It comes from the [Internet Archive's copy](https://archive.org/details/lifemindspirit0000unse).

## Why this edition

The book is in the public domain, but it is not on Project Gutenberg, Standard Ebooks, Wikisource or Faded Page.
There are only scans with their raw OCR.

That OCR is hard to read. It loses the italics, which Morgan leans on throughout, and garbles his old-style figures
(1 as I, 9 as g) and the Greek letters of his mind-story. His diagrams come through as a scatter of letters across the
text beside them.

## What the edition adds

- **Sections that link.** The lectures are divided into fifty numbered sections. Morgan's references to them (cf. § 34)
  are links, and the Contents lists every section with its page, as the printed Contents does.
- **The diagrams.** The chick's and the dog's schemas are set as type. The other diagrams, among them the steps of the
  decanting puzzle in the lecture on reasoning, are taken from the scan, cleaned, and described for screen readers.
- **The index, linked.** All 457 of its page numbers are links to their pages.
- **The italics.** None of the readings keeps them. They were recovered by measuring the slant of every word on the
  scan and checked by eye.
- **The 1926 page numbers.** Each original page is marked, so "go to page" in your reader uses the printed numbers,
  and the index matches them.
- **A layout that adapts.** Your reader's font, size and day, sepia and dark modes are respected.

## How accurate is it?

No paid OCR was used. The text was read from the scan by free readings: the Internet Archive's OCR of this copy and
of two other scanned copies (another of the London edition, and the American issue by Henry Holt, printed from the
same sheets), and Apple Vision's reading of all three. Where they differ, the reading most of them share was taken,
and every place where that did not settle it was checked on the scan.

- The corrections live in [`scripts/proofreading.py`](scripts/proofreading.py) and
  [`scripts/settled.py`](scripts/settled.py), each checked against the scan: misreadings all the readings shared
  (figures, Greek letters, words run together) and the book's two obvious misprints. The misprints are listed in
  [`proofreading/book-errors.md`](proofreading/book-errors.md) with the words as printed.
- Paragraphs, headings, quotations and verse were laid out from the position of every printed line.
- The index was read from the scan entry by entry, and every page number checked against the text.

A misreading that all the readings share can still slip through. Before you quote the book, check the scan: every
page is marked.

### Found a mistake?

[Open an issue](https://github.com/djstout/life-mind-and-spirit/issues) with the page number, what the edition says,
and what the scan says. Corrections confirmed against the scan go into the next release.

## Building it yourself

Everything is built from the readings of the scan in `proofreading/readings/` and `original/`, which are never
edited. All corrections live in the scripts and the lists in `proofreading/`, so every change to the text can be
traced.

You'll need Python 3 and Pillow. The PDF needs [WeasyPrint](https://weasyprint.org), and checking needs
[EPUBCheck](https://www.w3.org/publishing/epubcheck/). Remaking the readings of the scan needs macOS (for Apple
Vision), OpenJPEG, and the page images and OCR of the three copies from the Internet Archive (see `scripts/read_scan.py`,
`scripts/read_witnesses.py` and `docs/plan.md`). Their readings and the settled text are already in `proofreading/`, so
the steps from `layout.py` on need none of them.

```sh
python3 scripts/reconcile.py     # the readings compared and settled
python3 scripts/layout.py        # the text laid out from the settled readings and the line geometry
python3 scripts/notes.py         # (the book has no footnotes: an empty step kept for the pipeline)
python3 scripts/find_italics.py  # the italics, from the slant of each word
python3 scripts/build_epub.py    # the EPUB, in a few seconds
python3 scripts/check_epub.py    # XML errors, broken links and leftovers
python3 scripts/build_pdf.py     # the PDF (brew install weasyprint)
epubcheck "build/Life, Mind, and Spirit.epub"   # the official validator (brew install epubcheck)
```

### What's where

```
original/        the scan, its OCR (the Internet Archive's hOCR) and its page numbers
artwork/         the cover, and the figures cut from the scan (scripts/figures.py)
scripts/
  read_scan.py         the Apple Vision reading of every page
  read_witnesses.py    Apple Vision's reading of the two other copies
  reconcile.py         the readings compared and settled, word by word (settled.py: the places decided by eye)
  proofreading.py      every correction, checked against the scan
  text.py              the settled text with those corrections, which the other scripts read
  layout.py            paragraphs, headings, quotations, verse and the figures, from the position of each line
  read_slant.py        measures how much every word on the scan leans
  find_italics.py      turns that into the italics (italics_mark.py records each check)
  index_lines.py       the index entry by entry, from each line's indent (index_check.py checks it against the text)
  figures.py           cuts the figures from the scan
  build_epub.py        turns all that into the EPUB
  build_pdf.py         typesets the EPUB as a PDF
  check_epub.py        checks a build and counts known problems
  make_release.py      builds, checks and publishes a GitHub release
  tools/               the Apple Vision helpers the scripts compile
proofreading/    the readings, the settled text, the List of Publications, the index, the italics, the book's own
                 mistakes, and the note on the text
docs/            the plan
build/           the EPUB (the PDF is attached to releases instead)
```

## Copyright and sources

**This edition is in the public domain in the United States**, where works published in 1926 entered it in 2022.
C. Lloyd Morgan died in 1936, so it is also in the public domain wherever copyright lasts seventy years from the
author's death.

The scan comes from the [Internet Archive](https://archive.org/details/lifemindspirit0000unse).
