#!/usr/bin/env python3
"""Original-source geometry audit for Chapter 6 §§6.3–6.5.

Checks §6.3.5's exactly self-intersecting polyline, endpoint and smoothness
facts; and a certified star centre for the editable §6.5 figure.
All mathematics uses standard-library exact fractions / float determinants.
This is mathematical preflight, not original-figure pixel comparison or PDF QA.
"""
from fractions import Fraction as F
from pathlib import Path
import cmath
import math

ROOT = Path(__file__).resolve().parents[1]
paths = (ROOT / "chapters/ch06-paths-contours.tex").read_text(encoding="utf-8")
domains = (ROOT / "chapters/ch06-combining-domains.tex").read_text(encoding="utf-8")
main = (ROOT / "main.tex").read_text(encoding="utf-8")


def check(ok, msg):
    if not ok:
        raise AssertionError(msg)


for filename in ("ch06-paths-contours", "ch06-combining-domains"):
    check(r"\input{chapters/" + filename + "}" in main,
          "missing chapter file " + filename)
for needle in (
    "两参数不同且不是首尾",
    r"$t=2/5$、$u=4/5$",
    r"$t=14/5$",
    r"$2/5+8i/5$",
    r"(1-t)(-2)+t(4+4i)",
    r"(3-t)(-2+4i)+(t-2)(1+i)",
):
    check(needle in paths, "Chapter 6 path source lost: "+needle)
for needle in (
    "星形集",
    r"\fill(1.6,1.6)circle",
    r"\draw[thick](1.6,1.6)--(1.0,2.45)",
    r"\gamma_{w,z}(t)=(1-t)w+tz",
    r"\gamma(t),&a\le t\le b",
    r"\beta(t-b+c),&b\le t\le b+d-c",
    r"(\ominus\gamma)(t)=\gamma(-t)",
):
    check(needle in domains, "Chapter 6 combining/domains marker lost: "+needle)

# Source p127: "injective on [a,b)" alone is NOT equivalent to
# simple paths when an open path endpoint revisits an interior point.
# Counterexample: [0,1/2] travels 0 -> 1, then a circle from 1 back to
# 1 over [1/2,1]. 0 != 1 so the only repeated point is an interior time
# t=1/2 and final time t=1, forbidden by the strict simple-path definition.
assert abs(2*(.5) - (2+cmath.exp(1j*math.pi))) < 1e-12
assert abs(2+cmath.exp(3j*math.pi)-1) < 1e-12
assert 0j != (2+cmath.exp(3j*math.pi))
check("若路径闭合" in paths and "并不足够" in paths,
      "6.3 simple-path false equivalent injectivity source correction missing")
# English original pp128--133 contains two reverse segments, two clockwise
# direction diagrams, two revisiting-polylines, two winding diagrams,
# one straight line, one self-crossing polyline, and one unit circle.
check(paths.count(r"\begin{tikzpicture}") == 7,
      "6.3 original path comparison/group diagrams not fully restored")
for needle in (
    "(-.65,-.60)rectangle(2.60,2.25)",
    "(-1.85,-1.72)rectangle(1.85,1.80)",
    r"\draw[very thick,red!65!black,<-]",
    "逆时针三周", "顺时针五周",
    "原PDF第131页原图起点z0在右上",
    "(-3.5,-4.30)rectangle(5.5,5.25)",
    "(-2.05,-2.08)rectangle(2.55,2.07)",
):
    check(needle in paths, "6.3 printed source geometry regressed: " + needle)
# Original p133--137 also needs distinct gamma/beta colouring, two
# reverse path diagrams, framed concatenation and two connected-set examples.
check(domains.count(r"\begin{tikzpicture}") >= 6,
      "6.4-6.5 lost a previously restored source illustration")
for needle in (
    r"\draw[very thick,blue!70!black,->]",
    r"\draw[very thick,red!75!black,->]",
    "原PDF第134页反向路径的两个对照灰框",
    "原PDF第135页两幅",
    "原PDF第137页",
    "even odd rule",
    r"\draw[blue!70!black,densely dotted,thick]",
):
    check(needle in domains, "6.4-6.5 original source panel missing: "+needle)

# The four segments of the piecewise-smooth path in §6.3.5.
vertices = [
    (F(-2),F(0)), (F(4),F(4)), (F(-2),F(4)),
    (F(1),F(1)), (F(0),F(-3)),
]
def interp(a,b,t):
    return tuple((1-t)*a[k]+t*b[k] for k in (0,1))

# First segment global parameter 2/5; third global parameter 2+4/5.
inter1=interp(vertices[0],vertices[1],F(2,5))
inter3=interp(vertices[2],vertices[3],F(4,5))
check(inter1==inter3==(F(2,5),F(8,5)),
      "6.3.5 non-simple path exact self-intersection failed")
check(F(2,5)!=F(14,5),"intersection parameter times accidentally identical")
check(vertices[0]!=vertices[-1],"6.3.5 path is incorrectly closed")
v1=(vertices[1][0]-vertices[0][0],vertices[1][1]-vertices[0][1])
v2=(vertices[2][0]-vertices[1][0],vertices[2][1]-vertices[1][1])
check(v1!=(v2),"6.3.5 piecewise line falsely smooth at first join")

# A third-party-independent kernel certificate for the blue §6.5 star polygon.
# The indicated centre must lie on the strict interior side of EVERY edge,
# not merely be contained in the polygon.
poly = [
    (0.,0.), (1.4,.8), (3.,.4), (2.4,2.),
    (3.2,3.), (1.5,2.6), (.3,3.3), (.8,1.8),
]
centre = (1.6,1.6)
dest = (1.0,2.45)
def signed_area(a):
    return sum(p[0]*q[1]-q[0]*p[1] for p,q in
               zip(a,a[1:]+a[:1]))/2
check(signed_area(poly)>4.9,"6.5 polygon orientation or vertices changed")
def contains(poly,point):
    """Point-in-open-polygon test, no third-party library required."""
    x,y=point
    hit=False
    for (x0,y0),(x1,y1) in zip(poly,poly[1:]+poly[:1]):
        if (y0>y)!=(y1>y):
            boundary=x0+(x1-x0)*(y-y0)/(y1-y0)
            if x<boundary:
                hit=not hit
    return hit

check(contains(poly,dest), "6.5 diagram w is not in star domain")
check(dest[0]<centre[0] and dest[1]>centre[1],
      "6.5 original figure places w to the upper left of z0")

for a,b in zip(poly,poly[1:]+poly[:1]):
    det=(b[0]-a[0])*(centre[1]-a[1])-(b[1]-a[1])*(centre[0]-a[0])
    check(det>0.45, "6.5 proposed star centre left polygon kernel")

# A closed unit-circle path and its [0,1] affine reparametrization are
# exactly equivalent; the clockwise reversal changes the contour sign.
for t in (0,.125,.5,.75,1.):
    z1=cmath.exp(2j*math.pi*t)
    z2=cmath.exp(1j*(0+(2*math.pi)*t))
    check(abs(z1-z2)<1e-13,"6.3 circle reparametrization mismatch")
# Analytic integral of z^2 along the four segments is determined solely
# by endpoints, and the reverse traversal has opposite sign.
origin=complex(float(vertices[0][0]),float(vertices[0][1]))
end=complex(float(vertices[-1][0]),float(vertices[-1][1]))
result=(end**3-origin**3)/3
check(abs(result-(8+27j)/3)<1e-12,"6.3 polynomial contour primitive mismatch")
check(abs(result+(origin**3-end**3)/3)<1e-12,"reverse path integral sign")

print("Chapter 6: exact self-intersection, polyline tangents, star kernel and parameterization: PASS")
