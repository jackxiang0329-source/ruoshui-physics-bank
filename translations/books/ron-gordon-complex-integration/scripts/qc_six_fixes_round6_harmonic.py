#!/usr/bin/env python3
"""QC6: independently verify corrected harmonic-number endpoint bounds.

The analytical induction proof appears beside (1.6)/(1.7) in ch01-01.tex.
Numerical assertions serve as regression tests, not as that proof's substitute.
"""
from pathlib import Path

import mpmath as mp

mp.mp.dps = 65
H = mp.mpf(0)
strict_cases = 0
for n in range(1, 4097):
    H += 1 / mp.mpf(n)
    gap = H - 1 - mp.log(n) / (2 * mp.log(2))
    if n in (1, 2):
        assert abs(gap) < mp.mpf("1e-55"), (n, gap)
    else:
        assert gap > 0, (n, gap)
        strict_cases += 1
    if n & (n - 1) == 0:
        k = n.bit_length() - 1
        dyadic_gap = H - 1 - mp.mpf(k) / 2
        if n <= 2:
            assert abs(dyadic_gap) < mp.mpf("1e-55")
        else:
            assert dyadic_gap > 0

# log(2) = 2 * atanh(1/3) > 2/3 analytically.
assert mp.log(2) > mp.mpf(2) / 3
for n in range(3, 4096):
    increment = 1 / mp.mpf(n + 1) - mp.log(1 + 1/mp.mpf(n))/(2*mp.log(2))
    lower_bound = 1/mp.mpf(n + 1) - 1/(2*n*mp.log(2))
    assert increment >= lower_bound > 0, n

root = Path(__file__).resolve().parents[1]
source = root / "chapters/ch01-01.tex"
if source.is_file():
    txt = source.read_text(encoding="utf-8")
    first = txt.split(r"\tag{1.6}")[0].split(r"\begin{align}")[-1]
    second = txt.split(r"\tag{1.7}")[0].split(r"\tag{1.6}")[-1]
    assert r"&\ge 1+\frac12+" in first
    assert r"H_n>1+\frac12\log_2 n,\qquad n\ge3" in second
    assert r"d_{n+1}-d_n" in txt
print("PASS QC6: harmonic (1.6)/(1.7) endpoints and 4096-case regression")
