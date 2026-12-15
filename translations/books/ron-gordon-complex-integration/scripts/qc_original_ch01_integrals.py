#!/usr/bin/env python3
"""Regression for original PDF pp. 28--30, equations (1.52)--(1.65).

Checks exact finite-grid identities (not merely their limiting integrals),
the geometric exponential sum, proof domains and TeX source safeguards.
No optional dependencies.
"""
from fractions import Fraction
from math import e, exp, isclose, log
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "chapters/ch01-02-integrals.tex").read_text(encoding="utf-8")


def equation(label: str) -> str:
    for match in re.finditer(
        r"\\begin\{equation\}(.*?)\\end\{equation\}", src, re.S
    ):
        if rf"\tag{{{label}}}\label{{eq:{label}}}" in match.group(1):
            return match.group(1)
    raise AssertionError(f"missing equation {label}")


# Regressions directly in the actual, original-numbered TeX.
assert r"\sum_{k=0}^{n-1}" in equation("1.52")
assert r"\sum_{k=0}^{n}" not in equation("1.52")
assert r"m>-1\quad(m\in\R)" in equation("1.54")
assert r"(\e-1)\e^{1/n}" in equation("1.55")
assert r"\sum_{k=0}^{n-1}" in equation("1.57")
assert r"g_n-g_0" in equation("1.57")
assert r"\sum_{k=0}^{n-1}" in equation("1.58")
assert r"g_n-g_0" in equation("1.58")
assert r"\sum_{k=0}^{n-1}" in equation("1.60")
assert r"\sum_{k=1}^{n-1}" in equation("1.60")
assert r"f_{n-1}g_n-f_0g_0" in equation("1.60")
for phrase in ("原书条件缺漏", "原书证明范围校勘", "远离零点局部可积",
               "f(x)=x^{c-1}", "f_{n-1}\\to f(b)"):
    assert phrase in src, phrase

# n equal subintervals have exactly n sampling points.
for n in (1, 2, 3, 8, 20):
    step = Fraction(1, n)
    left_sum = sum((step for _ in range(n)), Fraction())
    old_extra_endpoint = sum((step for _ in range(n + 1)), Fraction())
    assert left_sum == 1 and old_extra_endpoint == 1 + step

    # Exact summation by parts for rational-valued polynomial data.
    a = Fraction(1, 5)
    delta = Fraction(1, n)
    f = lambda k: (a + k * delta)**2
    g = lambda k: (a + k * delta)**3
    lhs = sum((f(k) * (g(k + 1) - g(k)) for k in range(n)), Fraction())
    rhs = (f(n - 1) * g(n) - f(0) * g(0)
           - sum((g(k) * (f(k) - f(k - 1))
                  for k in range(1, n)), Fraction()))
    assert lhs == rhs, (n, lhs, rhs)
    assert sum((g(k+1)-g(k) for k in range(n)), Fraction()) == g(n)-g(0)

# Equality at finite n: previous third line lacked exp(1/n).
for n in (1, 2, 5, 16, 100):
    geometric_sum = sum(exp(k / n) for k in range(1, n + 1)) / n
    closed_form = (e - 1) * exp(1 / n) / (n * (exp(1 / n) - 1))
    assert isclose(geometric_sum, closed_form, rel_tol=2e-13)

# Negative nonintegral powers: the formula is an improper integral.
m = -0.5
delta = 1e-8
truncated = (1 - delta**(m + 1)) / (m + 1)
assert isclose(truncated, 2 * (1 - delta**0.5), rel_tol=1e-12)
# Merely defining f(0)=0 does not guarantee integrability near 0:
# f(x)=x**(c-1) for x>0 and c in (0,1) makes x**(-c)f(x)=1/x.
assert log(1 / 1e-8) > log(1 / 1e-4) > 0

print("PASS Ron Gordon pp28-30: exact grid identities, exp sum, "
      "real-exponent and improper-integral guards")
