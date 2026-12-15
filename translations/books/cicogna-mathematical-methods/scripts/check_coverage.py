#!/usr/bin/env python3
"""Static source coverage only; does not prove mathematics or PDF compilation."""
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parent.parent
main = (root / "main.tex").read_text(encoding="utf-8")
chapter1_questions = [
    "chapters/01-hilbert-complete.tex",
    "chapters/01-hilbert-fourier.tex",
    "chapters/01-linear-operators-a.tex",
    "chapters/01-linear-operators-b.tex",
    "chapters/01-linear-operators-c.tex",
    "chapters/01-linear-operators-d.tex",
    "chapters/01-linear-operators-f.tex",
    "chapters/01-linear-operators-g.tex",
    "chapters/01-linear-operators-h.tex",
]
chapter1_solutions = [
    "solutions/01-hilbert-complete.tex",
    "solutions/01-hilbert-fourier.tex",
    "solutions/01-linear-operators-a.tex",
    "solutions/01-linear-operators-b.tex",
    "solutions/01-linear-operators-c.tex",
    "solutions/01-linear-operators-d.tex",
    "solutions/01-linear-operators-e.tex",
    "solutions/01-linear-operators-f.tex",
    "solutions/01-linear-operators-g.tex",
    "solutions/01-linear-operators-h.tex",
    "solutions/01-linear-operators-i.tex",
]
chapter2_questions = [
    "chapters/02-complex-analytic.tex",
    "chapters/02-complex-integrals.tex",
    "chapters/02-complex-conformal.tex",
]
chapter2_solutions = [
    "solutions/02-complex-analytic.tex",
    "solutions/02-complex-integrals.tex",
    "solutions/02-complex-conformal.tex",
]

def check(paths, chapter, command, count):
    found = []
    for path in paths:
        source = (root / path).read_text(encoding="utf-8")
        if f"\\input{{{path}}}" not in main:
            sys.exit(f"FAIL missing main.tex input: {path}")
        pat = r"\\" + command + r"\{" + str(chapter) + r"\.(\d+)\}"
        found.extend(int(n) for n in re.findall(pat, source))
        begins = re.findall(r"\\begin\{([A-Za-z*]+)\}", source)
        ends = re.findall(r"\\end\{([A-Za-z*]+)\}", source)
        if sorted(begins) != sorted(ends):
            sys.exit(f"FAIL environment counts: {path}")
    expected = list(range(1, count + 1))
    if found != expected:
        sys.exit(f"FAIL Chapter {chapter} {command} sequence: {found}; expected {expected}")
    return len(found)

chapter3_questions = [
    "chapters/03-fourier-basics.tex",
    "chapters/03-fourier-operators.tex",
    "chapters/03-distributions.tex",
    "chapters/03-operators-cont.tex",
    "chapters/03-ode-greens.tex",
    "chapters/03-spatial-boundary-a.tex",
    "chapters/03-linear-systems.tex",
    "chapters/03-pde-heat-a.tex",
    "chapters/03-pde-wave-a.tex",
    "chapters/03-pde-laplace-a.tex",
    "chapters/03-laplace.tex",
]
chapter3_solutions = [
    "solutions/03-fourier-basics.tex",
    "solutions/03-fourier-operators.tex",
    "solutions/03-distributions.tex",
    "solutions/03-operators-cont.tex",
    "solutions/03-ode-greens.tex",
    "solutions/03-spatial-boundary-a.tex",
    "solutions/03-linear-systems.tex",
    "solutions/03-pde-heat-a.tex",
    "solutions/03-pde-wave-a.tex",
    "solutions/03-pde-laplace-a.tex",
    "solutions/03-laplace.tex",
]
q1 = check(chapter1_questions, 1, "Pb", 132)
s1 = check(chapter1_solutions, 1, "Sol", 132)
q2 = check(chapter2_questions, 2, "Pb", 48)
s2 = check(chapter2_solutions, 2, "Sol", 48)
q3 = check(chapter3_questions, 3, "Pb", 131)
s3 = check(chapter3_solutions, 3, "Sol", 131)

chapter4_questions = [
    "chapters/04-groups-basic.tex",
    "chapters/04-lie.tex",
    "chapters/04-representations-a.tex",
    "chapters/04-physics-symmetry.tex",
]
chapter4_solutions = [
    "solutions/04-groups-basic.tex",
    "solutions/04-lie.tex",
    "solutions/04-representations-a.tex",
    "solutions/04-physics-symmetry.tex",
]
q4 = check(chapter4_questions, 4, "Pb", 39)
s4 = check(chapter4_solutions, 4, "Sol", 39)

print(f"PASS: Chapter 1 {q1} questions/{s1} solutions; Chapter 2 {q2} questions/{s2} solutions; Chapter 3 {q3} questions/{s3} solutions; Chapter 4 {q4} questions/{s4} solutions.")


# Complete original-author answer index is checked by check_author_answers.py.
# Full sparse original-author-answer and bibliography coverage.
import runpy
runpy.run_path(str(root / 'scripts/check_author_answers.py'))

# Original source numbered figures (static link check).
runpy.run_path(str(root / 'scripts/check_source_figures.py'))

# Whole-repository TeX smoke test (not a compiler).
runpy.run_path(str(root / 'scripts/check_tex_syntax.py'))

# Reader-facing editorial language audit; strict mode is a separate release gate.
runpy.run_path(str(root / 'scripts/check_editorial.py'), run_name='__main__')
