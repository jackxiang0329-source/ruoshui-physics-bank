#!/usr/bin/env python3
"""Chapter 9 scoped source-regression + independent numerical residues.

Analytic derivations remain in qc-ch09-laurent-residues-20261101.md.
No original-PDF image comparison, TeX compilation, or publication acceptance.
"""
from pathlib import Path
import cmath
import math

ROOT = Path(__file__).resolve().parents[1]
part1 = (ROOT / "chapters/ch09-laurent-part1.tex").read_text(encoding="utf-8")
part2 = (ROOT / "chapters/ch09-laurent-part2.tex").read_text(encoding="utf-8")
resid = (ROOT / "chapters/ch09-residue-theorem-tools.tex").read_text(encoding="utf-8")
main = (ROOT / "main.tex").read_text(encoding="utf-8")

def check(ok, detail):
    if not ok:
        raise AssertionError(detail)

for name in ("ch09-laurent-part1", "ch09-laurent-part2",
             "ch09-residue-theorem-tools", "ch09-exercises"):
    check(r"\input{chapters/" + name + "}" in main, "missing TeX "+name)

for marker in (r"\frac1{2\pi i}",r"\sum_{n=-\infty}^{\infty}",
               r"\frac{f(w)}{(w-a)^{n+1}}"):
    check(marker in part1, "Laurent coefficient normalization: "+marker)
check(r"M\varepsilon^m" in part2, "removable singularity bound")
check(r"$\C\setminus\{0\}$ 上正则" in part1,
      "e^(1/z) complex regularity domain incorrectly rendered")
check("将复平面误写为实数集" in part1,
      "original printed PDF p196 R-vs-C typo correction note missing")
check(r"\frac1{2\pi i}\int_K f(z)" in resid,
      "residue contour coefficient missing 1/(2pi i)")

# §9.3.3 is a complex-variable limit. Its updated Taylor-based proof
# avoids invoking the real-variable l'Hopital theorem without extension.
for marker in (
    r"\sin z-z\cos z=\frac{z^3}{3}+O(z^5)",
    r"\frac{2z}{3}+O(z^3)\longrightarrow0",
    "避免将实变量洛必达法则未经说明直接推广到复变量",
):
    check(marker in resid, "9.3.3 rigorous complex Taylor limit lost: "+marker)
for z in (.05+.01j, .11+.07j, .2j, .3+.1j):
    ratio=2*(cmath.sin(z)-z*cmath.cos(z))/(z*cmath.sin(z))
    # Asymptotics: ratio = 2z/3 + O(z^3), not just a real-axis limit.
    check(abs(ratio-2*z/3)<.06*abs(z)**3,
          f"9.3.3 complex asymptotic expansion failed at z={z}")

for marker in (r"-\frac1{24}",r"\operatorname{Res}(e^{1/z},0)=1",
               r"\frac i2",r"-\frac i2",r"-1/120",
               r"\frac e{54}"):
    check(marker in resid, "chapter 9 residue source changed: "+marker)

# A separate trapezoidal numerical circle integral, normalized by 2pi*i.
# For periodic analytic functions, convergence is exceptionally rapid.
def true_residue(fn, center=0j, radius=0.71):
    # Direct trapezoid integral: integral/(2pi i) = sum f(z) dz/dtheta /(i*N).
    count=4096
    return sum((
        fn(center+radius*cmath.exp(2j*math.pi*k/count)) *
        radius*cmath.exp(2j*math.pi*k/count)
        for k in range(count)),0j)/count

cases=[
    (lambda z:(1-cmath.cos(z))/z**5, 0j, -1/24),
    (lambda z:cmath.exp(1/z), 0j, 1),
    (lambda z:(z-cmath.sin(z))/z**3, 0j, 0),
    (lambda z:(z-cmath.sin(z))/z**4, 0j, 1/6),
    (lambda z:(z-cmath.sin(z))/z**5, 0j, 0),
    (lambda z:(z-cmath.sin(z))/z**6, 0j, -1/120),
    (lambda z:2/(1-cmath.cos(2*z)), 0j, 0),
    (lambda z:1/(z*z+1), 1j, -0.5j),
    (lambda z:1/(z*z+1), -1j, 0.5j),
    (lambda z:cmath.exp(1j*z**3)/((z*z+1)*(z+2j)**3), 1j, math.e/54),
]
for n,(fn,a,expected) in enumerate(cases,1):
    radius=0.36 if a in (1j,-1j) else 0.71
    actual=true_residue(fn,a,radius)
    check(abs(actual-expected)<1e-7,
          f"independent contour residue {n}: {actual!r} != {expected!r}")

# Original p.183 typo must not restrict analyticity of exp(1/z) to R.
# The Laurent coefficient a_-1 is unchanged on any CCW centred circle
# in the punctured complex plane, regardless of its positive radius.
for radius in (0.3, 0.7, 1.5, 3.0):
    res=true_residue(lambda z: cmath.exp(1/z), 0j, radius)
    check(abs(res-1)<1e-9,
          f"p183 exp(1/z) residue on complex circle r={radius}: {res}")


# New original-PDF 193/204/205 page-verified figure invariants.
for marker in (
    "原PDF第193页初图",
    r"\draw[red!70!black,densely dashed,thin](0,0)circle(2.74);",
    r"\draw[blue!75!black,thick](90:1.36)--(90:2.20);",
    r"\draw[blue!75!black,thick](10:1.36)--(10:2.20);",
    "原著PDF第194页",
):
    check(marker in part1,"9.1 p193-194 original annular source marker lost: "+marker)
for marker in (
    "原PDF第204页", "原PDF第205页",
    r"\draw[blue!75!black,thick](-1.73,.18)--(-1.70,2.07);",
    r"\draw[blue!75!black,thick](-1.226,-.828)--(.08,-2.19);",
    "两条蓝色拼接线", "红箭头示抵消",
    "若 $\\Gamma$ 内没有奇点",
    r"\fill(-1.27,.86)circle(1.6pt);",
    r"\fill(1.40,-.53)circle(1.6pt);",
    r"\draw[blue!70!black,thick](-1.5,1.5)--(-2.40,-1.333333);",
):
    check(marker in resid,"9.2 p204-205 source or no-pole proof branch lost: "+marker)

def bcurve(a,b,c,d,n=100):
    for k in range(n):
        t=k/n
        v=1-t
        yield (v**3*a+3*v*v*t*b+3*v*t*t*c+t**3*d)
# Replicate the actual NEW source's ordered cubic segments for Gamma.
# This is independently numerically oriented rather than relying on a
# written "anticlockwise" label or on a visually plausible arrow.
segments=[
    (-2.71-1.71j,-1.71-1.45j,-1.05-1.80j,.08-2.19j),
    (.08-2.19j,1.10-1.76j,3.13-.02j,2.98+.92j),
    (2.98+.92j,2.92+1.66j,2.08+2.20j,1.40+1.75j),
    (1.40+1.75j,.80+.43j,.67+2.42j,.15+1.35j),
    (.15+1.35j,-.66+.55j,-.93+2.32j,-1.70+2.07j),
    (-1.70+2.07j,-2.79+1.91j,-3.26+.20j,-2.71-1.71j)
]
p=[z for seg in segments for z in bcurve(*seg)]
# Both p204 connection starts are exact radius-0.63 points.
check(abs(complex(-1.73,.18)-(-1.73-.45j))==.63,
      "upper connection does not begin exactly on the small circle")
check(abs(abs(complex(-1.226,-.828)-(-1.73-.45j))-.63)<1e-13,
      "lower connection does not begin on the small circle")
a=-1.73-.45j
turn=sum(cmath.phase((p[(j+1)%len(p)]-a)/(p[j]-a))
         for j in range(len(p)))
check(abs(turn-2*math.pi)<1e-9,
      "9.2.4 printed irregular contour must be oriented CCW and enclose a once")
# Given four non-crossing downward cuts from top boundary to lower
# boundary, the five poles must be in five DISTINCT strips, not merely
# all somewhere inside the outer curve.
cuts=[
    ((-1.5,1.5),(-2.4,-1.333333)),
    ((-.8,1.6),(-1.2,-2)),
    ((1,1.55),(.1,-2.7)),
    ((2.65,1.5),(1.2,-2.2)),
]
poles=[(-2.35,.57),(-1.27,.86),(-.26,-1.28),
       (1.40,-.53),(2.28,-.25)]
def cut_side(pt,start,end):
    x,y=start; u,v=end; X,Y=pt
    return (u-x)*(Y-y)-(v-y)*(X-x)
for k,z in enumerate(poles):
    sides=[cut_side(z,*cut)>0 for cut in cuts]
    check(sides==[True]*k+[False]*(4-k),
          f"9.2.5 p205 pole {k} is in wrong cut region: {sides}")
check(resid.count(r"\draw[blue!70!black,thick]")>=4,
      "9.2.5 four source cutting segments lost")
check(resid.count("red!80!black,->,thick")>=6,
      "9.2.5 pairwise opposite red cut arrows lost")
# Empty singularity set is a proper special case: the contour integral
# of an entire function is zero and the empty sum is 0.
check(abs(true_residue(lambda z:cmath.exp(z),0j,1.4))<1e-10,
      "9.2.5 zero-singularity Cauchy case incorrect")
# One and two simple enclosed poles, independently evaluated via real
# CCW circle quadrature and compared against algebraic residues.
f2=lambda z:1/(z-1)+1/(z+2)
check(abs(true_residue(f2,1+0j,.3)-1)<1e-8,
      "9.2.5 one enclosed pole wrong")
check(abs(true_residue(f2,0j,4)-2)<1e-8,
      "9.2.5 two enclosed poles wrong")

print("Chapter 9 Laurent normalization, source values and ten contour residues: PASS")
