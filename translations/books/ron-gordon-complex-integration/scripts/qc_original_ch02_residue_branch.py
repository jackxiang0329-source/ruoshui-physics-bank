#!/usr/bin/env python3
"""Ron Gordon original PDF pp47--54: residues, branch phases and limit-order QC.

Standard-library-only numeric/structural regression for the corrections in
chapters/ch02-01-poles.tex and chapters/ch02-02-branch-points.tex.
This is NOT a substitute for compiling/visually inspecting the complete book.
"""
import cmath
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
pole = (ROOT / "chapters/ch02-01-poles.tex").read_text(encoding="utf-8")
branch = (ROOT / "chapters/ch02-02-branch-points.tex").read_text(encoding="utf-8")

def eq(src, id):
    tag = rf"\tag{{2.{id}}}\label{{eq:2.{id}}}"
    assert src.count(tag) == 1, tag
    before = src.rsplit(tag, 1)[0]
    return before.rsplit(r"\begin{equation}", 1)[-1]

def integral_circle(f, rounds=1, n=2048, radius=1.0, center=0j):
    dt = rounds * 2*math.pi / n
    return sum(
        f(center + radius*cmath.exp(1j*(j+.5)*dt))
        * (1j*radius*cmath.exp(1j*(j+.5)*dt)*dt)
        for j in range(n)
    )

# Actual original-numbered formula coverage unchanged.
for n in range(14, 23):
    assert pole.count(rf"\tag{{2.{n}}}\label{{eq:2.{n}}}") == 1
for n in range(23, 37):
    assert branch.count(rf"\tag{{2.{n}}}\label{{eq:2.{n}}}") == 1

# (2.14): Only one differential; the original printed line contained two.
assert r"\frac{\dd\phi}{1-i(" in eq(pole,14)
assert "重复印了两次微分符号" in pole

# (2.16), (2.34), (2.35): limitations and nested order are explicit.
assert r"\lim_{\varepsilon_A\to0^+}\lim_{R\to\infty}" in eq(pole,16)
assert r"\lim_{\varepsilon_R\to0^+}\lim_{\varepsilon_A\to0^+}" in eq(branch,34)
assert r"\lim_{R\to\infty}" in eq(branch,35)
assert "并不恰等于" in branch

# Original PDF p50 incorrectly printed the second sqrt(-1) as -1.
assert r"\e^{-i\pi/2}=-i" in branch
assert "原书印刷错误" in branch
assert abs(cmath.exp(1j*math.pi/2)**2+1) < 1e-14
assert abs(cmath.exp(-1j*math.pi/2)**2+1)<1e-14
assert (-1)**2 != -1

# Pole at i of 1/(1+z**2) has residue 1/(2i).
for radius in (0.2, 0.6):
    v = integral_circle(lambda z:1/(1+z*z), -1, radius=radius, center=1j)
    assert abs(v + math.pi) < 1e-10, v

# The omitted winding numbers in the old verbal residue theorem matter.
for rounds in (1, 2, -1):
    v = integral_circle(lambda z:1/z, rounds)
    assert abs(v - 2j*math.pi*rounds) < 1e-10, (rounds,v)

# Simple zero of q need not yield a pole if numerator also vanishes.
# p(z)=z, q(z)=z: a removable singularity with residue 0.
p_at_0, qprime_at_0 = 0, 1
assert p_at_0/qprime_at_0 == 0
# p(z)=1+z, q(z)=z: a genuine simple pole with residue 1.
assert 1/qprime_at_0 == 1

# Finite branch-cut detour is 2*pi/(2+eps), not pi until eps->0.
for eps in (0.4, 0.1, 1e-3):
    value = 2*math.pi/(2+eps)
    assert value < math.pi
    assert abs(abs(value-math.pi) - math.pi*eps/(2+eps)) < 1e-14
assert abs(2*math.pi/(2+1e-7)-math.pi) < 1e-6

# Rigorous large-arc bound: |log(1+z^2)| controls the argument, too.
for R in (2, 3, 8, 25):
    bound = math.pi*R*(math.log(1+R*R)+math.pi)/(1+R*R)
    assert bound > 0
    for j in range(128):
        theta = (j+.5)*math.pi/128
        z = R*cmath.exp(1j*theta)
        assert abs(1-1j*z)**2 >= 1+R*R-1e-9
        assert abs(cmath.log(1+z*z)) <= math.log(1+R*R)+math.pi+1e-12
    assert "统一估计" in branch
assert "Ind}(C,z_k)" in pole
print("PASS Ron Gordon PDF47--54: residue winding, sqrt branch, "
      "finite branch limit, outer-arc bound")
