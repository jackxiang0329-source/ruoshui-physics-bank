#!/usr/bin/env python3
"""Original-book QC: four contour figures match their mathematical paths.

Verifies exact joins, directions, arc centers/radii, ordered segment labels,
and the TikZ source's shared parameter expressions. Only standard library.
"""
from math import sin, cos, asin, radians, sqrt, degrees
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1] / "figures"

def chk(actual, expected):
    assert abs(actual[0]-expected[0]) < 1e-12, (actual, expected)
    assert abs(actual[1]-expected[1]) < 1e-12, (actual, expected)

def p(cx, cy, r, deg):
    return (cx+r*cos(radians(deg)), cy+r*sin(radians(deg)))

def load(name, prefixes, num):
    src = (ROOT/name).read_text(encoding="utf-8")
    assert r"\begin{tikzpicture}" in src
    assert r"\end{tikzpicture}" in src
    assert r"\caption{" in src and r"\label{fig:" in src
    for k in range(1,num+1):
        assert "{$\\gamma_"+str(k)+"$}" in src, (name,k)
    for token in prefixes:
        assert token in src, (name,token)
    def n(key):
        match = re.search(r"\\pgfmathsetmacro\{\\"+key+r"\}\{([0-9.]+)\}",src)
        assert match, (name,key)
        return float(match.group(1))
    return src,n

s,n = load("pole-contour.tex",
    (r"270-\deltaAngle",r"-90+\deltaAngle",r"\draw[contourline]"),6)
a,r,R,c = (n(k) for k in ("epsA","epsR","outerR","poleY"))
d = degrees(asin(a/r)); y = c-sqrt(r*r-a*a)
assert 0<a<r and R>c+r
chk(p(0,c,r,270-d),(-a,y))
chk(p(0,c,r,-90+d),(a,y))
chk(p(0,0,R,0),(R,0))
chk(p(0,0,R,180),(-R,0))
assert s.count(r"\draw[contourline]")==6

s,n = load("branch-contour.tex",
    (r"90-\deltaAngle",r"-270+\deltaAngle",r"90-\etaAngle"),6)
a,r,R,c=(n(k) for k in ("epsA","epsR","outerR","branchY"))
d=degrees(asin(a/r)); e=degrees(asin(a/R))
y=c+sqrt(r*r-a*a); Y=sqrt(R*R-a*a)
assert 0<a<r and R>c+r and y<Y
chk(p(0,c,r,90-d),(a,y))
chk(p(0,c,r,-270+d),(-a,y))
chk(p(0,0,R,90-e),(a,Y))
chk(p(0,0,R,90+e),(-a,Y))
assert s.count(r"\draw[contourline]")==6

# Original Fig. 3.1: four-piece positive-axis keyhole, exact circular joins.
s,n = load("ch03-keyhole.tex",
    (r"360-\eta",r"-360+\delta",r"\outerX",r"\innerX"),4)
R,r,h=(n(k) for k in ("outerR","innerR","lipY"))
X=sqrt(R*R-h*h)
U=sqrt(r*r-h*h)
e=degrees(asin(h/R)); d=degrees(asin(h/r))
assert R>r>h>0
chk(p(0,0,R,e),(X,h))
chk(p(0,0,R,360-e),(X,-h))
chk(p(0,0,r,-d),(U,-h))
chk(p(0,0,r,-360+d),(U,h))
assert s.count(r"\draw[contourline]")==4

for name,sign in (("ch03-unit-positive.tex",1),("ch03-unit-negative.tex",-1)):
    s,n=load(name,(r"\angleOuter",r"\angleInner",r"\anglePole",
                   r"\poleDx",r"\innerX",r"\outX"),8)
    R,h,r,px,q = (n(k) for k in
                 ("outR","lipY","innerR","poleX","poleR"))
    assert R==1 and 0<h<min(q,r)
    X=sqrt(R*R-h*h); U=sqrt(r*r-h*h); D=sqrt(q*q-h*h)
    assert r<px-D and px+D<X
    a=degrees(asin(h/R)); b=degrees(asin(h/r)); c=degrees(asin(h/q))
    if sign==1:
        arcs=[((0,0,R,a,360-a),(X,h),(X,-h)),
              ((px,0,q,-c,-180+c),(px+D,-h),(px-D,-h)),
              ((0,0,r,-b,-360+b),(U,-h),(U,h)),
              ((px,0,q,180-c,c),(px-D,h),(px+D,h))]
    else:
        arcs=[((0,0,R,180+a,540-a),(-X,-h),(-X,h)),
              ((-px,0,q,180-c,c),(-px-D,h),(-px+D,h)),
              ((0,0,r,180-b,-180+b),(-U,h),(-U,-h)),
              ((-px,0,q,-c,-180+c),(-px+D,-h),(-px-D,-h))]
    for (cx,cy,rad,t0,t1),start,end in arcs:
        assert (t1>t0) if rad==R else (t1<t0)
        chk(p(cx,cy,rad,t0),start)
        chk(p(cx,cy,rad,t1),end)
    assert s.count(r"\draw[contour]")==4
    assert s.count(r"\draw[very thick]")==4
    print("PASS",name,"8 precisely joined directed contour segments")
print("PASS original figures 2.1, 2.2, 3.1, 3.2, 3.3: exact joins and angles")
