#!/usr/bin/env python3
"""Original PDF pp45-46: limits and ML inequality for the six-piece pole contour.

Real-branch arctan is the corrected (2.11), not the original incorrect log.
Uses no third-party modules.
"""
from __future__ import annotations
from math import asin, atan, cos, sin, pi, sqrt
from pathlib import Path
import cmath

root = Path(__file__).resolve().parents[1]
tex = (root / "chapters/ch02-01-poles.tex").read_text("utf-8")

def eq(n):
    marker=rf"\tag{{2.{n}}}\label{{eq:2.{n}}}"
    assert tex.count(marker) == 1, marker
    i = tex.index(marker)
    return tex[max(0,i-1100):i]

assert r"\lim_{\varepsilon_A\to0^+}\lim_{R\to\infty}" in eq(9)
assert r"\left|\int_{\gamma_6}" in eq(13)
assert "收敛对 $\\varepsilon_R$ 并不一致" in tex
assert r"\varepsilon_R=2\varepsilon_A" in tex
assert r"=-\frac{\pi}{6}\ne0" in tex

# Finite-R real segments are NOT identical to R=infinity expression.
e, R = .2, 2.0
finite = 2*(atan(R)-atan(e))
infinite = pi-2*atan(e)
assert abs(finite-infinite) > .9

def detour(e, radius):
    assert radius > e and radius < 1
    d = sqrt(radius*radius-e*e)
    return atan((e*e-1)/(2*e))-atan(((1-d)**2+e*e-1)/(2*e))

# For each fixed radius, the two vertical paths sum to zero.
for radius in (.15, .35, .7):
    assert abs(detour(1e-6, radius)) < 2e-5, radius

# But if radius=c*epsilon_A, the simultaneous limit is -arcsin(1/c).
for c in (1.5, 2, 3):
    e=1e-6
    val = detour(e, c*e)
    assert abs(val + asin(1/c)) < 4e-6, (c, val)
assert abs(detour(1e-6, 2e-6)+pi/6) < 4e-6

# Directly compute the complex upper semicircle and check ML.
R = 3
N = 4096
v = 0j
for j in range(N):
    theta = (j+.5)*pi/N
    z = R*cmath.exp(1j*theta)
    v += (1j*z/(1+z*z))*(pi/N)
assert abs(v) <= pi*R/(R*R-1)+1e-10
print("PASS original pp45-46: exact order of limits, nonuniform detour, ML")
