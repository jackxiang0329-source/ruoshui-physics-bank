#!/usr/bin/env python3
"""Verify that all eight original numbered figures are wired in.
This static test does NOT replace XeLaTeX or a source-image visual review.
"""
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parent.parent
main = (root / "main.tex").read_text(encoding="utf-8")
manifest = [
    ("2-1", "02-complex-integrals.tex", "2.28"),
    ("2-2", "02-complex-integrals.tex", "2.32"),
    ("2-3", "02-complex-integrals.tex", "2.33"),
    ("2-4", "02-complex-integrals.tex", "2.35"),
    ("2-5", "02-complex-integrals.tex", "2.38"),
    ("2-6", "02-complex-integrals.tex", "2.41"),
    ("2-7", "02-complex-integrals.tex", "2.42"),
    ("2-8", "02-complex-conformal.tex", "2.44"),
]

for figure, chapter, next_problem in manifest:
    path = f"figures/fig-{figure}.tex"
    chapter_path = f"chapters/{chapter}"
    if not (root / path).is_file():
        sys.exit(f"FAIL: source figure missing: {path}")
    if f"\\input{{{chapter_path}}}" not in main:
        sys.exit(f"FAIL: parent chapter not linked: {chapter_path}")
    ch = (root / chapter_path).read_text(encoding="utf-8")
    anchor = f"\\input{{{path}}}"
    problem = f"\\Pb{{{next_problem}}}"
    if ch.count(anchor) != 1 or ch.count(problem) != 1:
        sys.exit(f"FAIL: figure/problem link not unique: {figure}")
    if ch.index(anchor) > ch.index(problem):
        sys.exit(f"FAIL: figure appears after its first referenced problem: {figure}")
    tex = (root / path).read_text(encoding="utf-8")
    if tex.count(r"\begin{figure}") != 1 and tex.count(r"\begin{figure}[") != 1:
        sys.exit(f"FAIL: missing figure environment: {path}")
    if len(re.findall(r"\\begin\{figure\}", tex)) != 1:
        sys.exit(f"FAIL: figure begin count: {path}")
    if len(re.findall(r"\\end\{figure\}", tex)) != 1:
        sys.exit(f"FAIL: figure end count: {path}")
    if len(re.findall(r"\\begin\{tikzpicture\}", tex)) != 1 or len(re.findall(r"\\end\{tikzpicture\}", tex)) != 1:
        sys.exit(f"FAIL: TikZ environment count: {path}")
    if f"\\label{{fig:source-{figure}}}" not in tex:
        sys.exit(f"FAIL: source figure label missing: {path}")
    if len(re.findall(r"(?<!\\)\$", tex)) % 2:
        sys.exit(f"FAIL: unpaired math dollar in {path}")
print("PASS: all 8 source-numbered figure diagrams are linked in chapter 2")
