#!/usr/bin/env python3
"""Original-book restart QC: Chapter 1 real sequence domain/recurrence errata.

Independently verifies the n! recurrence and Chebyshev doubling for
negative, unit, and positive real initial data. Guards actual Chapter 1 TeX.
"""
from pathlib import Path
import mpmath as mp
mp.mp.dps = 65

def explicit(a, n):
    if abs(a) <= 1:
        return mp.cos(2**(n-1)*mp.acos(a))
    if a > 1:
        return mp.cosh(2**(n-1)*mp.acosh(a))
    if n == 1:
        return a
    return mp.cosh(2**(n-1)*mp.acosh(-a))

for initial in map(mp.mpf, ("-1.8", "-1.01", "-1", "-0.7", "0", "0.3", "1", "1.2")):
    recursive = initial
    for n in range(1, 7):
        assert abs(explicit(initial, n)-recursive) < mp.mpf("1e-40"), (
            initial, n, explicit(initial,n)-recursive
        )
        recursive = 2*recursive**2-1

a = 1
for n in range(12):
    assert a == mp.factorial(n)
    a = (n+1)*a

# Geometric-series degenerate case: a=0 converges for every finite real r.
for ratio in (-3, -1, 0, 1, 2.5):
    assert all(0*ratio**n == 0 for n in range(15))
# For nonzero a, r=1 gives non-Cauchy partial sums.
assert sum(1*1**n for n in range(10)) == 10

# The original n*a_n with a_0=1 defines 1,0,0,..., not factorials.
assert 0*1 == 0 != mp.factorial(1)
src = (Path(__file__).resolve().parents[1] /
       "chapters/ch01-01.tex").read_text(encoding="utf-8")
for expected in (
    "原书数列示例校勘",
    "若 $a=0$，则它是恒零级数",
    r"a_{n+1}&=(n+1)a_n",
    r"a_1<-1,\ n=1",
    r"a_1<-1,\ n\ge2",
    r"\operatorname{arccosh}(-a_1)",
    r"n!=\Gamma(n+1),\qquad n\ge0",
    r"\left(\frac{\pi}{2n}\right)\ (n\ge1)",
):
    assert expected in src, expected
print("PASS original Chapter 1: all real Chebyshev cases, factorial recurrence, domains")
