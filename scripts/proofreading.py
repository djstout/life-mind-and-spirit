"""Corrections to the reconciled text (proofreading/reconciled.md), each checked on the scan.

PROOFREADING: (PDF page, text as reconciled, text as printed). Each old text must occur exactly once on its page.

These are words every reading got wrong the same way, so the vote could not see them, and the book's obvious
misprints (listed in proofreading/book-errors.md and in the note on the text).
"""

PROOFREADING = [
    # the Greek letters of the mind-story (ε, μ beside the body-story's e, m), read as e and u
    (43, 'concomitant u to e.', 'concomitant μ to ε.'),
    (257, 'or mental aspect e or u. Each is (ee) or (mu).', 'or mental aspect ε or μ. Each is (eε) or (mμ).'),
    (258, 'really e or u as the case', 'really ε or μ as the case'),
    # words run together, or misread in italics
    (45, 'veference—one', 'reference—one'),
    (211, 'vadical behaviourism', 'radical behaviourism'),
    (212, 'Iam, at any given', 'I am, at any given'),
    (259, 'Wemay, perhaps', 'We may, perhaps'),
    (329, 'art. Ifyou', 'art. If you'),
    (184, 'effect just comes-', 'effect just comes—'),      # a dash at the line end, read as a hyphen
    # misprints
    (285, 'values as specalised', 'values as specialised'),
    (241, '(E. E., § 111)', '(E. E., § III)'),     # Emergent Evolution's § III: the old-style capitals read as figures
    # the decanting puzzle (p. 195): the diagram's figures, read in among the lines beside it, left out (figure 4)
    (219, 'iii. v. viii. that this is only one instance\nstart—o.\n0.\n8. of a plan applicable not only\nto units of volume but also to\n(I)\nO.\n5.\n3.\nunits of weight, or of length.\nImagery appropriate to\n(2)\n3.\n2.\n3.\nthese altered circumstances\nswiftly followed. Then con-\n(3) O. 2. 6. crete imagery was tacitly\ndropped. Interesting psy-\n(4)\n2.\nO.\n6.\nchologically, it does not\nseem to be essential to the\n(5)\n2.\n5.\nI. reasoning. What, then, is\nessential? Simple opera-\n(6)\n3.\n4.\nI. tions of subtraction and\naddition according to plan.\n() o. 4. 4. How, then, can 8 be reduced',
     'that this is only one instance\n\n\nof a plan applicable not only\nto units of volume but also to\n\n\n\n\nunits of weight, or of length.\nImagery appropriate to\n\n\n\n\nthese altered circumstances\nswiftly followed. Then con-\ncrete imagery was tacitly\ndropped. Interesting psy-\n\n\n\n\nchologically, it does not\nseem to be essential to the\n\n\n\nreasoning. What, then, is\nessential? Simple opera-\n\n\n\ntions of subtraction and\naddition according to plan.\nHow, then, can 8 be reduced'),
    (219, '6—5 = I; I + 3 = 4?', '6—5 = 1; 1 + 3 = 4?'),   # the figure 1 read as I
    (86, '§ II. Substantial', '§ 11. Substantial'),          # the section number 11 read as II
    # the book's misprints (proofreading/book-errors.md)
    (67, 'much or their life', 'much of their life'),
]

CORRECTIONS_1927 = []       # (the scripts' shared name for a later printing's corrections: none in this book)
