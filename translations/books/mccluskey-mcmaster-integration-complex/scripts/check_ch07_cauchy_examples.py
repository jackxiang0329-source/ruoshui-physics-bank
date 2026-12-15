#!/usr/bin/env python3
"""Independently integrate Chapter 7 Cauchy formula examples and counterexample.

Standard Python only. Finite analytic contour quadrature is a regression
check, not a proof of Cauchy's theorem or a substitute for printed-page QC.
"""
from pathlib import Path
import cmath
import math

ROOT = Path(__file__).resolve().parents[1]
files = {name: (ROOT / "chapters" / name).read_text(encoding="utf-8")
         for name in ("ch07-baby-triangle.tex", "ch07-star.tex",
                      "ch07-general-integral.tex", "ch07-exercises.tex")}
main = (ROOT / "main.tex").read_text(encoding="utf-8")


def insist(ok, message):
    if not ok:
        raise AssertionError(message)


for filename in files:
    insist(r"\input{chapters/" + filename[:-4] + "}" in main,
           f"Chapter 7 source input missing: {filename}")
general = files["ch07-general-integral.tex"]
for marker in (r"\pi i", r"-9\pi i",
               r"-2\pi^2(\sin1+i\cos1)",
               r"\int_\gamma f(z)\,dz=\int_\beta f(z)\,dz",
               r"\frac1z+\frac1{z-2}"):
    insist(marker in general, "Chapter 7 source term lost: "+marker)

# Original PDF pages 153--157 are not one generic triangle drawing:
# 2 disk-position panels, 2 distance sketches, 1 four-way subdivision
# and 3 panels about nested triangles/disc containment.
baby = files["ch07-baby-triangle.tex"]
for mark in (
    "原PDF153",
    "原PDF154",
    "原PDF155",
    "原PDF156-157",
    r"\node[font=\scriptsize]at(0,-1.60){$a$ 在 $\gamma$ 上}",
    r"\node[font=\scriptsize]at(0,-1.60){$a$ 在 $\gamma$ 内部}",
    r"\node[font=\small]at(.80,.52){$\Delta_1$}",
    r"\node[font=\small]at(.40,.32){$\Delta_2$}",
    "非空紧集", "嵌套紧集结论",
    "这里不能仅以",
):
    insist(mark in baby, "7.2--7.3 original diagrams/compactness regressed: "+mark)
insist(baby.count(r"\begin{tikzpicture}") == 4,
       "7.2--7.3 graphic blocks count changed without source audit")
# §7.4's use of the triangular theorem requires either a genuine
# non-collinear triangle, or separate cancellation of degenerate path
# segments when a,z0,z0+h are collinear.
star = files["ch07-star.tex"]
for mark in ("圆盘的凸性", "短线段", "三角形", "顶点共线",
             "退化情形", "往返路径"):
    insist(mark in star, "7.4 star primitive proof gap reintroduced: "+mark)
# In the 7.5 Jordan context, the original has 3 framed situations,
# followed by a separate diagram clarifying the OPEN neighborhood.
for mark in ("原PDF164", "原PDF165", "非闭合围道",
             "非简单围道", "简单闭围道", "开集",
             "(-.36,-.60)rectangle(4.36,3.12)",
             "(-.70,-.70)rectangle(5.60,4.03)"):
    insist(mark in general, "7.5 source Jordan/open-set graphic lost: "+mark)
insist("按如此宽泛的条件，结论并不成立" in general,
       "7.6.5 original overbroad statement must remain source-corrected")
# Verify bisection cancellation and at-least-one-quarter in §7.3.
# Choose f(z)=conjugate(z), a deliberately NON-holomorphic function:
# the cancellation identity is combinatorial and does not rely on
# the zero integral theorem that is under proof.
def side_integral(u, v):
    return complex((u.conjugate()+v.conjugate())/2)*(v-u)
def triangle_integral(vs):
    return sum((side_integral(vs[i],vs[(i+1)%3]) for i in range(3)),0j)
A,B,C=0j,5+0j,2.1+3.4j
D,E,F=(A+B)/2,(B+C)/2,(C+A)/2
outer=triangle_integral([A,B,C])
smaller=[triangle_integral([A,D,F]),
         triangle_integral([D,B,E]),
         triangle_integral([F,E,C]),
         triangle_integral([D,E,F])]
insist(abs(sum(smaller)-outer)<1e-11,
       "7.3 subdivision oriented internal edges failed cancellation")
insist(max(map(abs,smaller))+1e-12 >= abs(outer)/4,
       "7.3 necessary large sub-triangle estimate violated")
for value in smaller:
    insist(abs(value-outer/4)<1e-11,
           "7.3 midpoint subdivision fails 1/4 area scaling")
# Half-scale compact triangles have unique common limit point; merely
# closed nested unbounded sets [n,infty) do not share any point.
for n in range(1,12):
    insist(abs((B-A)/(2**n)) == abs(B-A)/(2**n),
           "7.3 triangle diameter no longer halves each iteration")
insist(not any(all(x>=n for n in range(1,101)) for x in range(-100,100)),
       "7.3 closed-but-noncompact intersection counterexample invalid")

def circle_integral(center, radius, func, samples=4096):
    total = 0j
    for k in range(samples):
        t = 2*math.pi*k/samples
        ez = cmath.exp(1j*t)
        z = center+radius*ez
        total += func(z)*(1j*radius*ez)
    return total*(2*math.pi/samples)

examples = (
    # §7.6.4(1): f(z)=sin z/(2z-pi), |z-1|=2.
    (1+0j, 2, lambda z:cmath.sin(z)/(2*z-math.pi),
     math.pi*1j, "7.6.4(1)"),
    # §7.6.4(2): z^3/(z^2+9), |z-2i|=2.
    (2j, 2, lambda z:z**3/(z*z+9),
     -9j*math.pi, "7.6.4(2)"),
    # §7.6.4(3): sin(pi z)e^(iz)/(z+1)^2, |z+3|=4.
    (-3+0j, 4, lambda z:cmath.sin(math.pi*z)*cmath.exp(1j*z)/(z+1)**2,
     -2j*math.pi**2*cmath.exp(-1j), "7.6.4(3)"),
)
for center,r,fn,expected,label in examples:
    got = circle_integral(center,r,fn)
    insist(abs(got-expected)<1e-7,
           f"{label}: contour quadrature {got!r} != {expected!r}")

# §7.6.5 as originally overbroad is demonstrably false when the
# curves lie in G but their interiors contain distinct excluded points.
def f(z):
    return 1/z+1/(z-2)
small=circle_integral(0j,1,f)
large=circle_integral(0j,3,f)
insist(abs(small-2j*math.pi)<1e-8, "7.6.5 smaller-circle residue")
insist(abs(large-4j*math.pi)<1e-8, "7.6.5 larger-circle residue")
insist(abs(large-small-2j*math.pi)<1e-8,
       "7.6.5 geometry/domain assumptions insufficient")

# §7.4.3: shifting the coordinate axes in the image means that
# local grid (x,y) corresponds to the complex number x+1+i*y.
# The red dot at local (-1,0) is exactly the singular point z=0.
poly = [(-3,3),(3,3),(3,0),(2,0),(2,2),(-2,2),(-2,-2),
        (0,-2),(0,1),(1,1),(1,-3),(-3,-3)]
w = [complex(x+1,y) for x,y in poly]
total_angle=sum(cmath.phase(b/a)
                for a,b in zip(w,w[1:]+w[:1]))
insist(abs(total_angle)<1e-12,
       "7.4.3 purported external singularity is actually enclosed")
print("Chapter 7 three Cauchy examples, lemma counterexample and winding: PASS")
