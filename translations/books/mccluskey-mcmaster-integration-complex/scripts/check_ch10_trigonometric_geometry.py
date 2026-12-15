#!/usr/bin/env python3
"""Chapter 10 §10.1: signed trigonometric parameters and half-angle regression.

This mathematical QA is based on original English PDF pp. 212--224,
including the source's illustrative triangles on pp. 214--216.
It checks both textual caveats and independent numeric integral values;
it is not a TeX compile or original-page visual acceptance test.
"""
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parents[1]
c1 = (ROOT / "chapters/ch10-unit-circle-part1.tex").read_text(encoding="utf-8")
c2 = (ROOT / "chapters/ch10-unit-circle-part2.tex").read_text(encoding="utf-8")
main = (ROOT / "main.tex").read_text(encoding="utf-8")
def check(cond, msg):
    if not cond:
        raise AssertionError(msg)

for name in ("ch10-unit-circle-part1", "ch10-unit-circle-part2"):
    check(r"\input{chapters/" + name + "}" in main,
          "main document lost chapter 10 source " + name)
check("图中的直角三角形只可按" in c1 and
      "下文 $\\beta$ 的配图同理" in c1,
      "10.1.1 signed a,b geometry translator caveat missing")
check("仅在 $0\\le t\\le1$ 时" in c2 and
      r"\theta=(2k+1)\pi" in c2,
      "10.1.3 half-angle triangle/substitution hypotheses missing")
check(r"\sqrt{a^2+b^2}\sin(\theta+\alpha)" in c1,
      "10.1.1 exact sin phase formula missing")
check(r"\sqrt{a^2+b^2}\cos(\theta-\beta)" in c1,
      "10.1.1 exact cos phase formula missing")
# Source PDF p213 has TWO distinct vertically stacked gray-bordered plots,
# following the introductory p212 wave graph. A bare \vspace between two
# TikZ pictures is not a paragraph break: preserve the real \par.
check("原PDF212页：第一幅典型正弦波" in c1 and
      "(-4.53,-2.43)rectangle(4.58,2.10)" in c1,
      "10.1 p212 first framed original wave graph missing")
check("原版PDF213页第一幅" in c1 and "原版PDF213页第二幅" in c1,
      "10.1 p213 two separate source graphs missing")
check(r"\end{tikzpicture}\par\medskip" in c1,
      "10.1 p213 first and second original graphs accidentally rendered side by side")
check(c1.count("(-3.92,-1.51)rectangle(3.92,2.90)") == 1 and
      c1.count("(-3.92,-.38)rectangle(3.92,2.18)") == 1,
      "10.1 p213 distinct frame dimensions lost")
check("上面三幅图中的第二幅" in c1,
      "10.1 p213 incorrect first/second picture reference returned")
# The large-amplitude curve crosses the horizontal axis; the smaller one
# is bounded below by 1-0.69=0.31, so no denominator pole occurs.
for i in range(101):
    t=-3.65+7.3*i/100
    large=1+1.43*math.cos(2.05*t)
    small=1+.69*math.cos(2.05*t)
    check(small>=.31-1e-12,
          "small p213 graph drops below its positive lower bound")
check(1-1.43<0 and 1+.69>0 and 1-.69>0,
      "p213 two parameter regimes not separated by threshold one")

check(r"\frac{2t}{1+t^2}" in c2 and
      r"\frac{1-t^2}{1+t^2}" in c2,
      "10.1.3 half angle identities missing")

for a,b in ((-3,4),(-2,-5),(3,-4),(0,7),(2,0),(0,-2),(4,6)):
    r=math.hypot(a,b)
    alpha=math.atan2(a,b)
    beta=math.atan2(b,a)
    for theta in (0.0,0.2,1.0,2.1,3.8,-2.2):
        lhs=a*math.cos(theta)+b*math.sin(theta)
        check(abs(lhs-r*math.sin(theta+alpha)) < 2e-13,
              f"sine phase quadrant failed for {(a,b,theta)}")
        check(abs(lhs-r*math.cos(theta-beta)) < 2e-13,
              f"cosine phase quadrant failed for {(a,b,theta)}")
for t in (-5.0,-2.0,-0.5,0.0,0.5,1.0,2.0,4.0):
    theta=2*math.atan(t)
    check(abs(math.sin(theta)-2*t/(1+t*t))<1e-13,
          f"half-angle sine identity for t={t}")
    check(abs(math.cos(theta)-(1-t*t)/(1+t*t))<1e-13,
          f"half-angle cosine identity for t={t}")

def simpson(f,a,b,N=12000):
    h=(b-a)/N
    return (f(a)+f(b)+sum(
        (4 if j%2 else 2)*f(a+j*h) for j in range(1,N)
    ))*h/3

integrals=[
  (lambda x:1/(5+2*math.cos(x)+3*math.sin(x)),
   -math.pi/2,math.pi/2,math.pi*math.sqrt(3)/9,"10.1.4"),
  (lambda x:1/(13+5*math.cos(x)),
   0,2*math.pi,math.pi/6,"10.1.10"),
  (lambda x:1/(17+8*math.cos(x)+9*math.sin(x)),
   0,2*math.pi,math.pi/6,"10.1.11"),
]
for f,a,b,expected,label in integrals:
    got=simpson(f,a,b)
    check(abs(got-expected)<2e-9,
          f"{label} original integral numerical disagreement")
check(r"\frac{\pi\sqrt3}{9}" in c2,
      "10.1.4 printed result not preserved")
check(c2.count(r"\frac\pi6")>=2,
      "10.1.10--11 printed values not preserved")

print("Chapter 10 §10.1: signed-angle identities, half-angle domain and 3 integrals: PASS")
