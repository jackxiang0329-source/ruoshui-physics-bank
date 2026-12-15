#!/usr/bin/env python3
"""Original Ron Gordon PDF pp35-39: analytic-function theorem & erratum guards.

Checks exact original-numbered TeX labels and mathematical counterexamples.
Run --math-only for a standalone arithmetic check without a repo checkout.
No third-party dependencies.
"""
from __future__ import annotations
import cmath
import math
from pathlib import Path
import sys

def close(a, b, tol=2e-11):
    assert abs(a-b) < tol, (a, b, abs(a-b))

def trap_contour(func, n=256, clockwise=False):
    sgn = -1 if clockwise else 1
    step = 2j * math.pi / n * sgn
    return sum(func(cmath.exp(step*k)) * (step*cmath.exp(step*k))
               for k in range(n))

# (1.97): the original PDF itself correctly prints i*pi != 0.
close(trap_contour(lambda z: z.real), 1j*math.pi)
# Holomorphic in a neighborhood of C, but not throughout its interior.
close(trap_contour(lambda z: 1/z), 2j*math.pi)
close(trap_contour(lambda z: 1/z, clockwise=True), -2j*math.pi)

# Cauchy's formula and orientation in Theorem 1.4.
a = .2 + .1j
fa = a*a + 1
close(trap_contour(lambda z: (z*z+1)/(z-a)), 2j*math.pi*fa)

# Argument principle: f(z) = z^2/(z - 1/2), Nz=2, Np=1.
close(trap_contour(lambda z: 2/z-1/(z-.5)), 2j*math.pi)

# Rouche's example: the strict inequality really is 255 < 256.
assert 15*2**4 + 7*2 + 1 == 255 < 256 == 2**8

# f(z)=|z|^2 has Cauchy--Riemann residuals (2*x,2*y).
# They vanish at 0 but not at (1,0), so it is not holomorphic near 0.
def cr_residual(x, y):
    return 2*x, 2*y
assert cr_residual(0, 0) == (0, 0)
assert cr_residual(1, 0) != (0, 0)

# Agreement of derivatives along every fixed ray does not imply the full limit.
# f(z) = z*x^2*y/(x^4+y^2); f(0)=0; f(z)/z follows q(x,y).
def q(x, y):
    return (x*x*y/(x**4 + y*y)) if (x or y) else 0.0
for slope in (-2, -1, 0, .5, 1, 3):
    assert abs(q(1e-7, slope*1e-7)) < 5e-7
close(q(1e-4, 1e-8), .5, tol=1e-14)

if "--math-only" not in sys.argv:
    root = Path(__file__).resolve().parents[1]
    tex = (root / "chapters/ch01-04-analytic.tex").read_text("utf-8")
    errata = (root / "notes/errata.md").read_text("utf-8")
    for i in range(87, 103):
        marker = rf"\tag{{1.{i}}}\label{{eq:1.{i}}}"
        assert tex.count(marker) == 1, marker
    for phrase in (
        "莫雷拉定理", "闭三角形", "在开集上解析",
        "使用式~\\eqref{eq:1.90}", r"\partial f/\partial x=0",
        r"z\overline z", "其所围闭区域", "逆时针定向",
        r"\oint_{|z|=1}f(z)\,\dd z=2\pi i",
    ):
        assert phrase in tex, phrase
    assert r"原书式~\eqref{eq:1.97}" not in tex
    assert r"原印 \(i\pi=0\)" not in errata
    assert "已核销的历史误报" in errata
print("PASS original PDF pp35-39: Cauchy, Morera, CR, argument and Rouche")
