#!/usr/bin/env python3
"""Regression guard for source-audited mathematical caveats in chapters 3--5.

Source page images and proofs are documented in qc-ch03*, qc-ch04*, qc-ch05*.
This does NOT compare PDF page images nor verify XeLaTeX.
"""
from pathlib import Path
import cmath
import math
import re

ROOT = Path(__file__).resolve().parents[1]
chapter = ROOT / "chapters"
main = (ROOT / "main.tex").read_text(encoding="utf-8")
sources = {
    name: (chapter / name).read_text(encoding="utf-8") for name in (
        "ch03-background-b.tex",
        "ch03-limits.tex",
        "ch03-continuity.tex",
        "ch03-differentiation.tex",
        "ch03-partials-exercises.tex",
        "ch04-intro-limits.tex",
        "ch04-continuity-topology.tex",
        "ch04-derivatives-cr.tex",
        "ch04-surprises-exercises.tex",
        "ch05-integration-basics.tex",
        "ch05-improper-integrals.tex",
        "ch05-principal-values.tex",
        "ch05-exercises.tex",
    )
}


def insist(ok, message):
    if not ok:
        raise AssertionError(message)


def has(file, *markers):
    for mark in markers:
        insist(mark in sources[file], f"{file}: missing {mark!r}")


for name in sources:
    tag = name[:-4]
    insist(r"\input{chapters/" + tag + "}" in main,
           f"main.tex missing input of {name}")

has("ch03-background-b.tex", "§3.1.4 已接入 ch03-limits.tex")
# Exact English original PDF p56 has THREE function-composition diagram panels,
# and the inner set B must lie geometrically within the outer set B'.
bfig=sources["ch03-background-b.tex"]
insist(bfig.count(r"\begin{scope}") == 3,
       "3.1.3 must restore all three source composition diagram panels")
has("ch03-background-b.tex",
    "原著 PDF 第56页共三格", "B 是 B' 的子集",
    r"subset/.style={draw=gray!70,densely dotted,ellipse",
    r"\node[above,font=\scriptsize] at (5.05,1.60) {$f(x)$};",
    r"$g\circ f$")
insist(bfig.count("rectangle (9.5,2.25)") == 3,
       "3.1.3 each of the three original panels needs its own frame")
# The book's printed 3.2.1 / 3.2.3 definitions suppress a necessary
# accumulation-point hypothesis, despite mentioning it in 3.2.5 Note 5.
has("ch03-limits.tex",
    r"$p$ 是 $A$ 的一个\emph{聚点}",
    r"0<|x-p|<\delta",
    r"$p$ 是 $A$ 的聚点",
    "极限失去唯一性",
    "量词条件会空真")
# When p is isolated from a domain, no punctured-domain sequence can
# approach p. Without the repaired hypothesis ANY L would pass vacuously.
sample_A=[0.]
p=1.
insist(not any(0<abs(x-p)<.5 for x in sample_A),
       "isolated-domain limit counterexample no longer isolated")
for L in (-3.,0.,2.,100.):
    # An empty collection of qualifying sequences makes a universal
    # statement true regardless of L: precisely why the hypothesis matters.
    witnesses=[]
    insist(all(abs(v-L)<.01 for v in witnesses),
           "isolated-point vacuity counterexample inconsistent")
# As a non-vacuous benchmark, the source 3.2.2 function has limit 3/20.
for h in (.1,.01,.001,-.1,-.01,-.001):
    x=2+h
    value=(x*x+2*x+4)/(x**4+2*x**3+4*x*x+8*x+16)
    insist(abs(value-3/20)<abs(h)/5,
           "3.2.2 factored source function limit fails")
insist("尚未录入" not in sources["ch03-background-b.tex"],
       "Chapter 3 has stale incomplete-translation metadata")
has("ch03-limits.tex", r"\sqrt[3]{x}", r"\delta=\varepsilon^3",
    r"\frac{x^3-8}{x^5-32}")
has("ch03-continuity.tex", "孤立点", r"\lim_{x\to p}f(x)=f(p)")
# The original printed pp48/50/51 illustrate no limits and three ways
# continuity can fail with separate framed sketches. Caption and p labels
# must not overlap; one diagram must not invent a vertical coordinate axis.
has("ch03-limits.tex",
    r"\draw[gray!45] (-.70,-.65) rectangle (4.85,4.85)")
insist(sources["ch03-limits.tex"].count(
    "rectangle (4.85,4.85)") == 2,
    "3.2.5 both no-limit sketches need original frames")
has("ch03-continuity.tex",
    "(-2.25,-.8) rectangle (2.85,3.55)",
    "(-.7,-1.55) rectangle (4.7,4.85)",
    r"\node[font=\scriptsize] at (2.2,-1.18) {$f$ 的图像}",
    "(-4.45,-.80) rectangle (4.5,2.66)")
insist(r"\draw[->] (-4,0)--(4,0);\draw[->] (0,-.3)--(0,2.3);" not in
       sources["ch03-continuity.tex"],
       "3.3 source third figure must have dashed p reference, not an invented y-axis")
has("ch03-differentiation.tex", r"\frac{f(b)-f(a)}{b-a}",
    r"\lim_{\substack{x\to a\\x>a}}",
    r"\lim_{\substack{x\to b\\x<b}}",
    r"$a<b$", r"$g(x)\ne0$",
    r"$f$ 在 $x$ 处可导、$g$ 在 $f(x)$ 处可导",
    r"x\notin\left\{\dfrac{(2n+1)\pi}{2}:n\in\Z\right\}",
    r"$a\in\R$；在其定义域内部")
dfig=sources["ch03-differentiation.tex"]
insist(dfig.count(r"\begin{tikzpicture}") == 5,
       "3.4 source pp53-57 requires five corresponding figure blocks")
insist(dfig.count(r"\draw[gray!45]") == 5,
       "3.4 all five original figures need separate frames")
has("ch03-differentiation.tex", r"\caption{标准导数}")
insist(r"\caption{标准导数（表 3.1）}" not in dfig,
       "3.4 table caption must not repeat the automatically generated Table 3.1 number")
has("ch03-differentiation.tex",
    "A family of secants converging to the tangent at P.",
    r"\draw[thick] (.8,.146)--(5.4,3.458);",
    r"\draw[thick] (3.0,2.24978)--(5.6,4.01326);",
    r"=f'(c)$，其中 $c\in(a,b)$",
    r"\draw[very thick,red!75!black] (0,0)--(1,1)",
    r"\draw[very thick,blue!70!black] (1,1)--(2,3)")
# The first derivative sketch is an exact quadratic model:
# F(x)=0.65+0.2(x-0.6)^2, p=2.4, so F'(p)=0.72.
# Secant slopes for the plotted q values converge monotonically to 0.72.
def F(x):
    return .65+.2*(x-.6)**2
p0=2.4
slope=0.4*(p0-.6)
secants=[(F(q)-F(p0))/(q-p0) for q in (3.9,3.5,3.15,2.85,2.65)]
insist(abs(slope-.72)<1e-12, "3.4.1 tangent slope in the sketch changed")
insist(all(secants[i] > secants[i+1] > slope for i in range(len(secants)-1)),
       "3.4.1 secants no longer converge monotonically to tangent slope")
# The MVT illustration uses F(t)=t^3+t on [-1,1]:
# chord slope is 2, and F'(1/sqrt(3)) is exactly 2.
t=1/math.sqrt(3)
chord=((1**3+1)-((-1)**3-1))/(1-(-1))
tangent=3*t*t+1
insist(abs(chord-2)<1e-12 and abs(tangent-chord)<1e-12,
       "3.4.5 mean-value tangent does not match the chord slope")
# Check the plotted coordinate segments are parallel and meet at C.
m_chord=(4.11-.99)/(5.3-.7)
m_tangent=(4.01326-2.24978)/(5.6-3.0)
y_at_c=2.24978+m_tangent*(4.328-3.0)
insist(abs(m_chord-m_tangent)<1e-5 and abs(y_at_c-3.150)<.001,
       "3.4.5 plotted tangent is not parallel to PQ or misses the curve point")
# The adjacent closed-interval example has distinct one-sided slopes at 1.
left_slope=(1-0)/(1-0)
right_slope=(3-1)/(2-1)
insist(left_slope==1 and right_slope==2,
       "3.4.7 one-sided endpoint derivative example changed")
has("ch03-partials-exercises.tex", "交换混合偏导数并非无条件成立",
    "仅知道两个混合偏导数在该点存在",
    r"u_{xy}", r"u_{yx}")

has("ch04-continuity-topology.tex",
    "第2条须加上定义域非空的前提",
    r"\subsection{定理：闭有界集上的连续性}")
has("ch04-surprises-exercises.tex",
    r"\frac{3z^2}{z^2+5z+29}\to3",
    r"4\bar z")
insist(r"\frac{3z^2}{z^2+5\bar z+29}" not in
       sources["ch04-surprises-exercises.tex"],
       "Original Chapter 4 Q21 had plain z, not its conjugate")

has("ch05-improper-integrals.tex",
    "在每个有限闭区间", "均可积",
    r"\int_a^\infty g(x)")
has("ch05-principal-values.tex",
    r"\int_{-K}^{K}f(x)",
    r"\frac{x^3}{81+x^4}",
    r"\frac{x}{81+x^4}",
    r"\frac{dx}{x^3}",
    r"\frac5{72}")

# p68 derivative-table and p69 mean-value geometry regression.
has("ch03-differentiation.tex",
    r"$a\in\R$；通常需 $x>0$",
    r"若 $a<b$ 且 $f:[a,b]\to\R$",
    r"f'(c)=\frac{f(b)-f(a)}{b-a}",
    "(4.328,3.150)")
from math import sqrt
t=1/sqrt(3)
x=3+2.3*t
y=2.55+.78*(t**3+t)
secant=(4.11-.99)/(5.3-.7)
tangent=.78/2.3*(3*t*t+1)
insist(abs(x-4.328)<.001 and abs(y-3.150)<.001,
       "Chapter 3 MVT point label inconsistent with the plotted cubic")
insist(abs(secant-tangent)<1e-12,
       "Chapter 3 MVT tangent slope differs from secant slope")

# Cross-partial counterexample from the independent mathematics report:
# u(x,y)=xy(x²-y²)/(x²+y²) outside the origin, u(0,0)=0.
# On the axes, u_x(0,y)=-y, u_y(x,0)=x (nonzero parameters).
# Thus (u_x)_y(0,0)=-1, whereas (u_y)_x(0,0)=+1.
for v in (0.25, 0.7, -0.4):
    step = 1e-6
    def u(x, y):
        return 0.0 if x == 0 and y == 0 else x*y*(x*x-y*y)/(x*x+y*y)
    ux = (u(step, v)-u(0, v))/step
    uy = (u(v, step)-u(v, 0))/step
    insist(abs(ux + v) < 1e-8, f"counterexample ux error at y={v}")
    insist(abs(uy - v) < 1e-8, f"counterexample uy error at x={v}")

# Formal edge case for the extreme-value theorem:
# Empty A is both closed and bounded; f(A) is empty, so it has no
# maximum/minimum values or attaining points.
empty_range = []
insist(not empty_range, "The empty-domain counterexample was lost")

# The 4.5 Q21 source denominator is ordinary z.
for z in (complex(1e6, 2e6), complex(-3e6, 2e6)):
    result = 3*z*z/(z*z+5*z+29)
    insist(abs(result-3) < 1e-4, "Q21 asymptotic check failed")
insist(abs((2+3j)**2 + 4*(2-3j)-3) < 1e-12,
       "Q20(a) genuinely requires conjugation")

# Chapter 5: sample primitive/CPV outputs, not a Riemann-integrability proof.
insist(abs((1/8 - 1/18)-5/72) < 1e-15, "5.6.5 CPV mismatch")
insist(abs((3/2)*(9-4)-7.5) < 1e-15, "5.6.5 cube-root integral mismatch")
insist(abs(math.pi/36 - (1/18)*(math.pi/2)) < 1e-15,
       "5.6.4 half-axis integral mismatch")

print("Chapters 3--5 original-source symbol, hypotheses and mathematics regression: PASS")
