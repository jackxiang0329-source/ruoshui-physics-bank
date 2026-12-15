#!/usr/bin/env python3
"""Chapter 10 §10.2 original-semicircle geometry and residue regression.

Original English PDF pages 227 and 231 draw a *closed* contour made of
[-K,K] and the upper semicircle. Both Chinese figures must join exactly.
Checks are source/geometry/numeric, not final PDF visual certification.
"""
from pathlib import Path
import math
import cmath

ROOT=Path(__file__).resolve().parents[1]
c1=(ROOT/"chapters/ch10-infinite-semicircle-part1.tex").read_text(encoding="utf-8")
c2=(ROOT/"chapters/ch10-infinite-semicircle-part2.tex").read_text(encoding="utf-8")
main=(ROOT/"main.tex").read_text(encoding="utf-8")
def check(v,msg):
    if not v:
        raise AssertionError(msg)

for name in ("ch10-infinite-semicircle-part1","ch10-infinite-semicircle-part2"):
    check(r"\input{chapters/"+name+"}" in main, "main.tex misses "+name)
for k,src in enumerate((c1,c2),1):
    check(r"\draw[blue!70!black,very thick](-4,0)--(4,0);" in src,
          f"10.2 figure {k}: real-axis segment not joined to semicircle")
    check(r"\draw[blue!70!black,very thick,->](1.3,0)--(2.1,0);" in src,
          f"10.2 figure {k}: visible positive real-axis arrow lost")
    check("arc(0:90:4)" in src and "arc(90:180:4)" in src,
          f"10.2 figure {k}: positive upper semicircle missing")
    check("(-4,0)--(3.9,0)" not in src and "(-4,0)--(3.8,0)" not in src,
          f"10.2 figure {k}: old gap reopened")
check(r"\node at(-2.9,1.2){$\gamma_K$};" in c2,
      "10.2.3 contour label overlaps semicircle")
check(r"\node at(-2.8,2.8){$\gamma_K$};" not in c2,
      "10.2.3 old colliding label reintroduced")

# The closed CCW mathematical path in both panels:
# [-4,4] followed by upper-arc z=4*exp(i*t), t in [0,pi].
# Its area, by Green's theorem, equals 1/2*pi*4^2.
radius=4.0
N=40000
h=math.pi/N
area=0.
for k in range(N):
    t=(k+0.5)*h
    z=radius*cmath.exp(1j*t)
    dz=1j*z*h
    area+=(z.conjugate()*dz).imag/2
check(abs(area-8*math.pi)<1e-8,
      "upper-half contour is not anticlockwise enclosing area 8pi")

# Original §10.2.1: f=(8z²−5z+37)/((z²+4)(z²+9)).
r1=sum((8*z*z-5*z+37)/(4*z**3+26*z) for z in (2j,3j))
check(abs(r1+17j/12)<1e-13, "10.2.1 original residues altered")
check(abs(2j*math.pi*r1-17*math.pi/6)<1e-12,
      "10.2.1 final integral should be 17pi/6")
check(r"\frac{17\pi}{6}" in c1, "10.2.1 Chinese result lost")

# Original §10.2.3: f=(40z²+48z+64)/(z⁴+64).
r2=sum((40*z*z+48*z+64)/(4*z**3) for z in (2+2j,-2+2j))
check(abs(r2+6j)<1e-13,"10.2.3 original residues altered")
check(abs(2j*math.pi*r2-12*math.pi)<1e-11,
      "10.2.3 integral should be 12pi")
check(r"\boxed{12\pi}" in c2, "10.2.3 Chinese result lost")
print("Chapter 10 §10.2 two closed CCW semicircles, clear label and exact residues: PASS")
