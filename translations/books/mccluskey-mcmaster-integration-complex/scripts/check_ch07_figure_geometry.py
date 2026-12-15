#!/usr/bin/env python3
"""Preflight source-matched geometry of the three Chapter 7 star domains.

This verifies a mathematical certificate, not pixel-to-pixel artistic fidelity.
Green 1: rectangle (convex); Green 2: union of 2 rectangles with a common
star center; Green 3: simple star-shaped polygon whose kernel contains c.
All associated blue/red contour line segments must lie strictly inside.
"""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
EPS=1e-7
ORIGIN=(-1.0,0.0)  # red marked 0 in the original grid illustrations

def area(poly):
    return sum(a[0]*b[1]-b[0]*a[1]
               for a,b in zip(poly,poly[1:]+poly[:1]))/2

def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def inside_polygon(poly,p):
    # standard ray-crossing predicate; strict interior is checked separately.
    x,y=p
    hit=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y):
            xhit=(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]
            if xhit>x:hit=not hit
    return hit

def on_segment(a,b,t):
    return (a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]))

def contains_rect(r,p):
    x0,y0,x1,y1=r
    return x0+EPS<p[0]<x1-EPS and y0+EPS<p[1]<y1-EPS

def check():
    tex=(ROOT/"chapters/ch07-star.tex").read_text(encoding="utf-8")
    if tex.count(r"\fill[green!48]")!=4:
        raise AssertionError("Expected four fill rectangles/polygons for three green regions")
    if "图形校勘提示" in tex or "仍需补绘" in tex:
        raise AssertionError("Visible draft/production note is in book text")

    gamma1=[(1,3),(3,3),(3,0),(2,0),(2,2),(1,2),(1,3)]
    green1=(.55,-.5,3.45,3.45)
    if contains_rect(green1,ORIGIN):
        raise AssertionError("Green1 contains excluded zero")
    for a,b in zip(gamma1,gamma1[1:]):
        for k in range(41):
            if not contains_rect(green1,on_segment(a,b,k/40)):
                raise AssertionError("Gamma1 leaves its green star domain")

    gamma2=[(-3,-1),(-3,3),(1,3),(1,2),(-2,2),(-2,-1),(-3,-1)]
    vertical=(-3.5,-1.45,-1.6,3.5)
    horizontal=(-3.5,1.55,1.45,3.5)
    center2=(-2,2)
    if not (contains_rect(vertical,center2)
            and contains_rect(horizontal,center2)):
        raise AssertionError("Green2 rectangles lack common star center")
    if contains_rect(vertical,ORIGIN) or contains_rect(horizontal,ORIGIN):
        raise AssertionError("Green2 contains excluded zero")
    for a,b in zip(gamma2,gamma2[1:]):
        for k in range(41):
            v=on_segment(a,b,k/40)
            if not (contains_rect(vertical,v) or contains_rect(horizontal,v)):
                raise AssertionError("Gamma2 leaves its green star domain")

    gamma3=[(-3,-1),(-2,-1),(-2,-2),(0,-2),(0,1),
            (1,1),(1,-3),(-3,-3),(-3,-1)]
    green3=[(-3.6,-.5),(-2.5,-.5),(-.8,-1.75),(-.35,-1.75),
            (-.35,1.7),(1.2,1.7),(1.2,-3.1),(-3.6,-3.1)]
    center3=(0,-2.5)
    signed=1 if area(green3)>0 else -1
    if not inside_polygon(green3,center3) or inside_polygon(green3,ORIGIN):
        raise AssertionError("Green3 kernel/origin inclusion broken")
    # Exact linear half-plane test: for a simple oriented polygon all edges
    # see the proposed star center on their interior side, so center is in
    # the polygon's kernel (not just on a sampled contour).
    for a,b in zip(green3,green3[1:]+green3[:1]):
        if signed*cross(a,b,center3)<=EPS:
            raise AssertionError("Green3 center lies outside the kernel")
    for a,b in zip(gamma3,gamma3[1:]):
        for k in range(81):
            if not inside_polygon(green3,on_segment(a,b,k/80)):
                raise AssertionError("Gamma3 leaves the green star domain")
    print("PASS Chapter 7.4.3 geometric certificate: 3 editable green domains,")
    print("all three contours enclosed, excluded zero outside, all domains star-shaped")
    print("NOT VERIFIED: exact visual fidelity of every original source figure")

if __name__=="__main__":
    check()
