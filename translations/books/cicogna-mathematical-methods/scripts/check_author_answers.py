#!/usr/bin/env python3
"""Original author answer index verification, not a mathematical or PDF proof.
Source: Cicogna, original printed pp.145–179 / PDF pp.152–186.
The source itself prints original question 1.109 twice (once out of order).
The translation uses one subsection for 1.109 with a note on the second occurrence.
"""
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parent.parent
main = (root / "main.tex").read_text(encoding="utf-8")
expected = {"1":[2,3,4,5,6,7,11,12,13,14,16,17,18,19,20,22,23,24,25,26,27,29,30,31,32,33,34,38,39,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,65,66,68,69,70,71,72,73,74,75,76,78,79,80,81,82,83,84,86,87,88,89,90,91,92,93,94,95,96,97,98,101,102,103,104,106,107,108,109,110,113,115,117,118,119,120,121,122,123,124,125,126,127,128,129,131],"2":[1,4,5,6,7,8,10,14,15,16,17,18,19,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,44,45,47,48],"3":[4,7,9,10,11,12,13,14,18,19,20,21,22,23,24,25,29,30,31,32,33,34,35,37,38,39,41,42,43,44,45,46,47,48,49,51,52,53,54,55,56,57,58,59,60,64,65,66,67,68,69,70,73,74,75,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,112,113,114,116,117,118,119,122,124,125,126,127,128,130],"4":[5,7,8,9,10,11,12,13,14,16,17,18,19,24,27,28,29,30,31,33,34,35,37,38,39]}
files = {"1":["appendices/author-answers-ch1.tex"],"2":["appendices/author-answers-ch2.tex"],"3":["appendices/author-answers-ch3.tex"],"4":["appendices/author-answers-ch4.tex"]}
for chapter in (1, 2, 3, 4):
    paths = files[str(chapter)]
    actual = []
    for p in paths:
        if not (root / p).is_file():
            sys.exit(f"FAIL missing appendix: {p}")
        if f"\\input{{{p}}}" not in main:
            sys.exit(f"FAIL appendix not linked in main.tex: {p}")
        c = (root / p).read_text(encoding="utf-8")
        actual += [int(s) for s in re.findall(r"\\subsection\*\{作者答案（" + str(chapter) + r"\.(\d+)）\}", c)]
        if len(re.findall(r"(?<!\\)\$", c)) % 2:
            sys.exit(f"FAIL unmatched dollar delimiter: {p}")
        begins = sorted(re.findall(r"\\begin\{([^}]+)\}", c))
        ends = sorted(re.findall(r"\\end\{([^}]+)\}", c))
        if begins != ends:
            sys.exit(f"FAIL unbalanced LaTeX environments: {p}")
    if actual != expected[str(chapter)]:
        sys.exit(f"FAIL original answer index for chapter {chapter}: {actual}")
    print(f"PASS original author chapter {chapter}: {len(actual)} sparse source entries")

bib = "appendices/source-bibliography.tex"
if f"\\input{{{bib}}}" not in main:
    sys.exit("FAIL missing bibliography input in main.tex")
bibtext = (root / bib).read_text(encoding="utf-8")
if len(re.findall(r"\\item(?:\s|$)", bibtext, re.M)) != 29:
    sys.exit("FAIL bibliography: expected 29 references in two categories")
if not re.search(r"\\documentclass\[.*a4paper", main):
    sys.exit("FAIL A4 not declared in main.tex")
print("PASS original sparse answer titles: 272 unique, 273 source occurrences including repeated 1.109; bibliography: 29")
