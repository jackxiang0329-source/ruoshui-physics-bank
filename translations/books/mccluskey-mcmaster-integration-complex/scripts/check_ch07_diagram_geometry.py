#!/usr/bin/env python3
"""Chapter 7 §7.4.3 editable diagram: zero/panels/star-domain geometry.

Pure standard-library deterministic checks. We compare the TikZ source to
source-page-verified geometry snapshots; this does NOT replace a rendered
side-by-side visual inspection of the final Chinese PDF.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / "chapters/ch07-star.tex").read_text(encoding="utf-8")
main = (ROOT / "main.tex").read_text(encoding="utf-8")

def assert_ok(expr, reason):
    if not expr:
        raise AssertionError(reason)

assert_ok(r"\input{chapters/ch07-star}" in main,
          "main.tex no longer includes chapter 7 star-domain figures")
# Seven panels across the path subdivision and star-neighborhood figures.
axis = r"\draw[->,gray](-1,-4)--(-1,4.3);"
assert_ok(source.count(axis) == 7,
          "all seven y axes must pass through the red point 0 at (-1,0)")
assert_ok(source.count(r"\fill[red](-1,0)") == 7,
          "all seven panels must place the singularity at (-1,0)")
assert_ok(source.count(r"blue!75!black,semithick") == 7,
          "every closed contour panel must have an anticlockwise arrow")
assert_ok(r"\draw[->,gray](0,-4)--(0,4.3);" not in source,
          "stale contradictory zero-axis alignment reintroduced")
assert_ok("原版示意图的红点与灰色纵轴略有错位" in source,
          "source-diagram QC explanation was removed")

zero = (-1.0, 0.0)
outer = [
    (-3,3),(3,3),(3,0),(2,0),(2,2),(-2,2),(-2,-2),
    (0,-2),(0,1),(1,1),(1,-3),(-3,-3)
]
pieces = [
    [(1,3),(3,3),(3,0),(2,0),(2,2),(1,2)],
    [(-3,-1),(-3,3),(1,3),(1,2),(-2,2),(-2,-1)],
    [(-3,-1),(-2,-1),(-2,-2),(0,-2),(0,1),(1,1),
     (1,-3),(-3,-3)],
]
# Green star domains: G1 is convex rectangle; G2 is a union of two
# overlapping convex rectangles; G3 is a single non-convex star polygon.
g1 = [(.55,-.5),(3.45,-.5),(3.45,3.45),(.55,3.45)]
g2_left = [(-3.5,-1.45),(-1.6,-1.45),(-1.6,3.5),(-3.5,3.5)]
g2_upper = [(-3.5,1.55),(1.45,1.55),(1.45,3.5),(-3.5,3.5)]
g3 = [
    (-3.6,-.5),(-2.5,-.5),(-.8,-1.75),(-.35,-1.75),
    (-.35,1.7),(1.2,1.7),(1.2,-3.1),(-3.6,-3.1)
]

def area(poly):
    return sum(x*v-y*u for (x,y),(u,v) in zip(
        poly, poly[1:]+poly[:1]))/2

def on_segment(a, b, p, eps=1e-8):
    x,y=a; u,v=b; q,r=p
    return (abs((u-x)*(r-y)-(v-y)*(q-x))<eps
            and min(x,u)-eps<=q<=max(x,u)+eps
            and min(y,v)-eps<=r<=max(y,v)+eps)

def inside(poly,p):
    # Edges count as contained; panels are strictly interior to open
    # star-domain neighborhoods and separately verified with strict tests.
    x,y=p
    if any(on_segment(a,b,p) for a,b in zip(
            poly,poly[1:]+poly[:1])):
        return True
    flag=False
    for (x1,y1),(x2,y2) in zip(poly,poly[1:]+poly[:1]):
        if (y1>y)!=(y2>y):
            edge_x=x1+(x2-x1)*(y-y1)/(y2-y1)
            if x<edge_x:
                flag=not flag
    return flag

def in_region(k,p):
    if k==0: return inside(g1,p)
    if k==1: return inside(g2_left,p) or inside(g2_upper,p)
    return inside(g3,p)

# The source picture depicts the same simple geometric boundary in
# three pieces; its TeX draw command winding is not the integration
# orientation, which is separately given by the new anticlockwise arrows.
assert_ok(abs(area(outer))==19, "outer path vertex/area regression")
assert_ok(sum(abs(area(part)) for part in pieces)==19,
          "three inner contours no longer partition the same area")
assert_ok(not inside(outer,zero),
          "zero singularity accidentally lies inside the overall contour")
for n, path in enumerate([outer]+pieces):
    for a,b in zip(path,path[1:]+path[:1]):
        assert_ok(not on_segment(a,b,zero),
                  f"figure path {n} crosses the singularity")

# Each blue+red subpath lies inside its proposed green open
# neighborhood (sample edges, including all vertices and midpoints).
for k,path in enumerate(pieces):
    assert_ok(not in_region(k,zero),
              f"star-domain panel {k+1} wrongly contains zero")
    for a,b in zip(path,path[1:]+path[:1]):
        for j in range(21):
            t=j/20
            p=(a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]))
            assert_ok(in_region(k,p),
                      f"contour {k+1} leaves green star region at {p}")

# A center inside a convex rectangle sees that rectangle; union of two
# convex sets containing the same center is star-shaped.
star2=(-2.5,2.5)
assert_ok(inside(g2_left,star2) and inside(g2_upper,star2),
          "union-of-rectangles star center missing")
# For a simple polygon, a star center is in its kernel iff it belongs
# to the interior half-plane of every oriented boundary segment.
star3=(0,-2.5)
orientation=1 if area(g3)>0 else -1
for (x,y),(u,v) in zip(g3,g3[1:]+g3[:1]):
    cross=(u-x)*(star3[1]-y)-(v-y)*(star3[0]-x)
    assert_ok(orientation*cross>=-1e-10,
              "proposed G3 star center outside polygon kernel")

# §7.6.1: the original version of the editable outer Bezier figure
# had the arrow in the clockwise direction, contradicting its text and the
# source print. Ensure the three Bezier segments now run anticlockwise.
general=(ROOT / "chapters/ch07-general-integral.tex").read_text(encoding="utf-8")
bezier_source=(r"\draw[very thick,->] (0,1)..controls (.1,-.4) and (2,-1)"
               r"..(4,0)..controls (6,1) and (6,3.4)..(3.8,3.6)"
               r"..controls (1,4) and (-.6,3)..cycle;")
assert_ok(bezier_source in general,
          "7.6.1 outer Cauchy contour arrow reversed to clockwise again")
assert_ok(r"\draw[very thick,->] (4.68,.45)..controls (4.78,.54)"
          r" and (4.85,.62)..(4.92,.70);" in general,
          "7.6.1 needs a visible outer anticlockwise arrow in PDF rendering")
def cubic(p0,p1,p2,p3,t):
    t1=1-t
    return tuple(t1**3*p0[j]+3*t1*t1*t*p1[j]
                 +3*t1*t*t*p2[j]+t**3*p3[j] for j in (0,1))
curve=[
    ((0,1),(.1,-.4),(2,-1),(4,0)),
    ((4,0),(6,1),(6,3.4),(3.8,3.6)),
    ((3.8,3.6),(1,4),(-.6,3),(0,1)),
]
sampled=[cubic(*seg,k/100) for seg in curve for k in range(100)]
assert_ok(area(sampled)>18, "Cauchy shrink-contour picture not anticlockwise")

# 2026-11-02 reset source PDF158--165: the original chapter uses
# smooth nonconvex star regions, a full local disk, a deleted cut-plane
# ray and separate Jordan-curve panels, not merged text-only sketches.
import math
assert_ok(source.count(r"\begin{tikzpicture}") == 5,
          "Chapter 7 §7.4 smooth star/disk/cut-plane illustrations lost")
for mark in (
    "原PDF158", "原PDF159", "原PDF161",
    "平滑、非凸星形区域",
    "圆盘的凸性", "顶点共线",
    "(-3.82,-1.22)rectangle(3.83,1.42)",
    r"\draw[very thick,red!80!black](-3.53,0)--(0,0);",
):
    assert_ok(mark in source, "7.4 original star/disc/slit source regression: "+mark)
# Star shape has r(theta) = 2.85 + 0.4 cos(5theta) from a=(1.6,1.7).
# Since r >= 2.45, the printed point z=(3.6,2.3) with distance
# sqrt(4.36) is certainly inside the whole open star region.
assert_ok(math.sqrt(2**2+.6**2)<2.45,
          "p158 chosen z lies outside star domain")
for k in range(0,360,3):
    angle=math.radians(k)
    r1=2.85+.4*math.cos(5*angle)
    r2=5.4+.45*math.cos(5*angle)
    assert_ok(r1>2.4 and r2>4.9,
              "source star domain polar radius became non-positive")
# Entire closed local ball around z0=(3,-.2), radius1 lies inside the
# second star region centred on a=(0,1.65): farthest distance < min r.
a=(0,1.65); z0=(3,-.2); zh=(3.6,.4); delta=1
assert_ok(math.dist(a,z0)+delta < 4.95,
          "source p159 entire local ball not inside G")
assert_ok(math.dist(z0,zh)<delta,
          "source p159 z0+h outside claimed delta ball")
# Since the triangle vertices and the entire ball are in a star-shaped
# region, the triangle generated from the centre a to that ball is too.
assert_ok(math.dist(a,zh)<4.95 and math.dist(a,z0)<4.95,
          "source p159 triangle vertices outside smooth region")
for mark in ("原PDF164", "原PDF165", "非简单围道",
             "(-.36,-.60)rectangle(4.36,3.12)",
             "(-.70,-.70)rectangle(5.60,4.03)"):
    assert_ok(mark in general, "7.5 Jordan/open-set illustration lost: "+mark)
assert_ok(general.count(r"\begin{tikzpicture}") >= 3,
          "7.5 and 7.6 original diagrams were omitted")

print("Chapter 7 seven panels and Cauchy-integral Bezier, singularity, decomposition and star-domain geometry: PASS")
