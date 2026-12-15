#!/usr/bin/env python3
"""QC6 regression: same-page formula mislinks must never pass preflight.

A PDF link to the correct *page* can still target the wrong equation:
the Poppler page-only test cannot detect this case. This negative test
asserts matching actual AMS named destinations, with reference multiplicity.
"""
from collections import Counter

from pdf_exact_links import exact_link_failures, source_to_destination

aux = (
    r"\newlabel{eq:1.1}{{{1.1}}{4}{Chapter}{AMS.2}{}}" + "\n"
    + r"\newlabel{eq:1.2}{{{1.2}}{4}{Chapter}{AMS.3}{}}"
)
refs = ["1.1", "1.2", "1.1"]
correct = Counter({("1.1", "AMS.2"): 2, ("1.2", "AMS.3"): 1})
assert source_to_destination(aux) == {"1.1": "AMS.2", "1.2": "AMS.3"}
assert not exact_link_failures(refs, aux, correct)

# Both equations are on physical PDF page 4. A wrong-page-only validator
# would accept this misdirected click because the destination page is still 4.
swapped = correct.copy()
swapped[("1.1", "AMS.2")] -= 1
swapped[("1.1", "AMS.3")] += 1
errors = exact_link_failures(refs, aux, swapped)
assert errors and "incorrectly targeted" in errors[0], errors

# An additional valid link must not disguise a missing one.
masked = correct.copy()
masked[("1.2", "AMS.3")] -= 1
masked[("1.1", "AMS.2")] += 1
assert exact_link_failures(refs, aux, masked)

# Changing only visible numbering must fail.
wrong_number = correct.copy()
wrong_number[("1.2", "AMS.3")] -= 1
wrong_number[("1.1", "AMS.3")] += 1
assert exact_link_failures(refs, aux, wrong_number)

# Missing annotations and mismatched compiled labels must fail.
missing = correct.copy()
missing[("1.2", "AMS.3")] -= 1
assert exact_link_failures(refs, aux, missing)
bad_aux = aux.replace(r"\newlabel{eq:1.1}{{{1.1}}", r"\newlabel{eq:1.1}{{{1.99}}", 1)
try:
    exact_link_failures(refs, bad_aux, correct)
except ValueError:
    pass
else:
    raise AssertionError("wrong printed formula did not raise ValueError")


# Real PDF fixture: an additional clickable (1.1) leading to an external
# destination must not be ignored simply because it is NOT an AMS link.
# Meanwhile a TOC-style plain "1.1" is not a formula reference.
from pathlib import Path
from tempfile import TemporaryDirectory

import fitz
from pdf_exact_links import named_formula_links

with TemporaryDirectory(prefix="qc6-nonams-") as directory:
    path = Path(directory) / "wrong-target.pdf"
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "See (1.1) and section 1.1")
    formula_rect = page.search_for("(1.1)")[0]
    toc_rect = page.search_for("1.1")[-1]
    for rect in (formula_rect, toc_rect):
        page.insert_link({
            "kind": fitz.LINK_URI,
            "from": rect,
            "uri": "https://example.com",
        })
    doc.save(str(path))
    doc.close()
    links, problems = named_formula_links(path)
    assert not links
    assert len(problems) == 1 and "non-AMS" in problems[0], problems

print("PASS QC6: same-page wrong AMS target, extra non-AMS formula link, "
      "bad label, duplicate and missing-link regressions")

