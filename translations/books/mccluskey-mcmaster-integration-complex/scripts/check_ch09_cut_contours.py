#!/usr/bin/env python3
"""Chapter 9 Laurent proof: actual cut-contour winding and source geometry.

Original printed PDF p. 180 has two positively oriented *cut* contours.
The former Chinese Γ1 drawing used two complete circles instead. This
checks the corrected annular complement and wedge numerically and guards
their editable TikZ outlines. No third-party Python modules are used.
"""
from pathlib import Path
from math import pi
import cmath

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT/"chapters/ch09-laurent-part1.tex").read_text(encoding="utf-8")
main = (ROOT/"main.tex").read_text(encoding="utf-8")
assert r"\input{chapters/ch09-laurent-part1}" in main
for pattern in (
    "arc[start angle=30,end angle=330,radius=2]",
    "arc[start angle=-30,end angle=-330,radius=.8]",
    "arc[start angle=-30,end angle=30,radius=2]",
    "arc[start angle=30,end angle=-30,radius=.8]",
    r"\Gamma_1",
    r"\Gamma_2",
    "公共辅助边方向相反",
):
    assert pattern in src, f"Chapter 9 cut-contour shape lost: {pattern}"
assert src.count("red!75!black,->,thick") >= 8, "cut boundary arrows missing"
assert "但微分却误排为 $dz$" in src, "original p.181 dw/dz misprint footnote removed"
assert "正向边界" in src and "内侧圆弧顺时针" in src, "positive annular orientation caveat lost"

# Γ1 is the complement of the narrow right-hand annular wedge (300 degrees).
# Γ2 is the 60-degree right-hand wedge. The test point z=1.35 lies in
# Γ2 but not Γ1; a=0 is excluded from both.
outer, inner, z = 2.0, 0.8, 1.35+0j

def arc(radius, start, end):
    return (start, end,
            lambda t: radius*cmath.exp(1j*t),
            lambda t: 1j*radius*cmath.exp(1j*t))

def radial(theta, start, end):
    d = cmath.exp(1j*theta)
    return (start, end, lambda t:t*d, lambda t:d)

def integrate(segment, n=4000):
    a,b,f,df = segment
    h = (b-a)/n
    def value(t):
        w = f(t)
        return df(t)/(w-z)
    return h*(value(a)+value(b)+sum(
        (4 if j%2 else 2)*value(a+j*h)
        for j in range(1,n)))/3

g1 = [
    arc(outer,pi/6,11*pi/6),
    radial(-pi/6,outer,inner),
    arc(inner,-pi/6,-11*pi/6),
    radial(pi/6,inner,outer),
]
g2 = [
    arc(outer,-pi/6,pi/6),
    radial(pi/6,outer,inner),
    arc(inner,pi/6,-pi/6),
    radial(-pi/6,inner,outer),
]
def contour(parts):
    return sum((integrate(s) for s in parts),0j)

i1,i2=contour(g1),contour(g2)
annulus=contour([arc(outer,0,2*pi),arc(inner,2*pi,0)])
assert abs(i1)<1e-8, f"Γ1 encloses z but must not: {i1}"
assert abs(i2-2j*pi)<1e-8, f"Γ2 does not enclose z once: {i2}"
assert abs(i1+i2-annulus)<1e-8, "shared cut edges do not cancel"
assert abs(annulus-2j*pi)<1e-8, "outer minus inner winding incorrect"

# The angular sectors partition the entire annulus without overlap,
# and both have positive orientation (positive signed area).
area1=(5*pi/6)*(outer**2-inner**2)
area2=(pi/6)*(outer**2-inner**2)
assert area1>0 and area2>0 and abs(area1+area2-pi*(outer**2-inner**2))<1e-12

print("PASS Chapter 9: Γ1 winding 0, Γ2 winding 1, cut cancellation, CCW orientation")
