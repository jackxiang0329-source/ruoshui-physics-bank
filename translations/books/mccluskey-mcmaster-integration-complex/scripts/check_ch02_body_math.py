#!/usr/bin/env python3
"""Scoped chapter-2 regression of source alignment and mathematical edge cases.

Static checks and independent finite arithmetic, NOT a full TeX/PDF build.
"""
from pathlib import Path
import cmath
import math
import re

BASE = Path(__file__).resolve().parents[1]
ch21 = (BASE / "chapters/ch02-what-are-complex-numbers.tex").read_text(encoding="utf-8")
ch22 = (BASE / "chapters/ch02-complex-plane.tex").read_text(encoding="utf-8")
ch23 = (BASE / "chapters/ch02-series-de-moivre.tex").read_text(encoding="utf-8")
ex = (BASE / "chapters/ch02-exercises.tex").read_text(encoding="utf-8")
main = (BASE / "main.tex").read_text(encoding="utf-8")


def check(ok, msg):
    if not ok:
        raise AssertionError(msg)


for path in ("ch02-what-are-complex-numbers", "ch02-complex-plane",
             "ch02-series-de-moivre", "ch02-exercises"):
    check(r"\input{chapters/" + path + "}" in main,
          "Chapter 2 main.tex does not input " + path)

for text, count, label in (
    (ch21, 7, "2.1"),
    (ch22, 9, "2.2"),
    (ch23, 17, "2.3 and 2.4"),
):
    num = len(re.findall(r"^\\subsection\{", text, re.M))
    check(num == count, f"Expected {count} subsections in {label}, found {num}")

check("尚未录入" not in ch21, "Obsolete 'untranslated' notice in 2.1")
check("判别式为零的边界情况" in ch21
      and r"$b^2-4ac=0$" in ch21
      and r"$x=-b/(2a)$" in ch21,
      "2.1 original quadratic formula overlooked zero discriminant")
for token in (
    "(-9.0,-2.7) rectangle (7.0,7.9)",
    "(-20,-3.9) rectangle (8.5,24)",
    r"\node[above left,font=\scriptsize] at (B)",
    r"\node[below right,font=\scriptsize] at (A)",
):
    check(token in ch21, "2.1 math picture label/viewport regression: " + token)

check("辐角公式要求 $z\\ne0$、$w\\ne0$" in ch22,
      "Missing nonzero-argument restriction")
check("可能退化为共线三点" in ch22,
      "Missing collinear-degenerate triangle geometry restriction")
check("当 $z=0$ 时，级数只有常数项 $1$ 非零" in ch23,
      "Missing geometric-series zero exception")
check("以下设 $0<|z|<1$" in ch23,
      "Invalid geometric ratio test at z=0")
check("$0/0$" in ch23, "Missing explicit ratio-test warning")
# Original PDF p53 Ex.15(c) is mathematically FALSE as printed.
# The corrected original-body wording uses the unit-root angles 2kπ/17;
# it must keep the printed mistake visible in a translator erratum note.
for marker in (
    r"\sin\frac{2\pi}{17}+\sin\frac{4\pi}{17}",
    r"\sin\frac{32\pi}{17}=0",
    r"\cot(\pi/34)>0",
    "编辑性修复",
):
    check(marker in ex, "Ex.15(c) printed-error editorial correction lost: "+marker)
raw_sin_sum=sum(math.sin(k*math.pi/17) for k in range(1,17))
corrected_sin_sum=sum(math.sin(2*k*math.pi/17) for k in range(1,17))
cos_sum=sum(math.cos(k*math.pi/17) for k in range(1,17))
check(abs(raw_sin_sum-1/math.tan(math.pi/34))<1e-12
      and raw_sin_sum>10, "Ex.15(c) original erroneous claim not recognized")
check(abs(corrected_sin_sum)<1e-12,
      "Ex.15(c) editorial repaired unit-root sine sum incorrect")
check(abs(cos_sum)<1e-12,
      "Ex.15(d) originally correct cosine sum changed erroneously")

check(r"\section{习题}" in ex and r"\begin{enumerate}" in ex,
      "Chapter 2 original numbered exercises section absent")

# Two algebraic representations must agree.
a, b = 3 - 0.5j, -7 + 6j
check(abs(a*b - (-18 + 21.5j)) < 1e-13, "2.1 complex product fails")
check(abs((4-18j)*(2+9j) - 170) < 1e-13, "2.1 real-valued product fails")

# Original PDF pp33--34: both conjugate/modulus and polar-coordinate
# diagrams include horizontal coordinate projection segments, plus properly
# placed Re/Im labels inside the editable figure border.
for marker in (
    "(-1.95,-2.85) rectangle (5.45,3.55)",
    r"\draw[gray!70] (0,2)--(Z)",
    "(-2.2,-.9) rectangle (6.9,3.95)",
    r"\draw[gray!65] (0,2.6)--(Z) (Z)--(4,0)",
    r"\node[left] at (0,2.6) {$\operatorname{Im}(z)=y$}",
):
    check(marker in ch22, "2.2 coordinate-projection TikZ regressed: " + marker)

# Original printed p.22: arctan(|y|/|x|) is only defined if x != 0,
# and the reference angle on the imaginary axis is pi/2, not acute.
check("$x\\ne0$" in ch22 and "参考角就是 $\\pi/2$" in ch22,
      "2.2 coordinate-axis inverse-trig boundary case disappeared")
check("可能退化为共线三点" in ch22,
      "2.2 nondegenerate similar-triangle caveat disappeared")

# Source p.26: parallelogram has z upper-left, w lower-right, their
# sum slightly left of the imaginary axis; check vector addition exactly.
W = complex(2.9,-.25)
Z = complex(-3.25,2.7)
S = complex(-.35,2.45)
check(abs(W+Z-S) < 1e-12, "2.2 parallelogram does not represent w+z")
check(Z.real < S.real < 0 < W.real,
      "2.2 parallelogram no longer matches original source point order")
for marker in ("(2.9,-.25)","(-3.25,2.7)","(-.35,2.45)",
               "(Z)--(S)--(W)"):
    check(marker in ch22, "2.2 parallelogram source geometry changed: "+marker)

# Original p.27 fig: 1 at (1.5,0), w slightly above/right of 1,
# z far upper-right, wz higher and to the left of z. Red/blue
# triangles are similar because P = W*Z/E under scale=1.5.
E = 1.5
W = 1.8+.6j
Z = 2.5+3.7j
P = 1.52+5.44j
check(abs(W*Z/E-P)<1e-12, "2.2 red similar triangle incorrectly scaled")
check(0 < W.imag < Z.imag < P.imag and P.real < Z.real,
      "2.2 multiplication diagram original point order lost")
for marker in ("(1.5,0)","(1.8,.6)","(2.5,3.7)","(1.52,5.44)",
               r"\draw[red!75!black,thick] (O)--(Z)--(P)--cycle"):
    check(marker in ch22, "2.2 multiplication TikZ changed: "+marker)

# Both original printed pp27--28 figures show the SAME z and wz;
# the illustrated angles agree with the complex product, not two ad hoc
# independent drawings. SVG/TikZ angles are rounded to 0.001 degrees.
theta_z = math.degrees(cmath.phase(Z))
theta_w = math.degrees(cmath.phase(W))
theta_p = math.degrees(cmath.phase(P))
check(abs(theta_z+theta_w-theta_p)<1e-11,
      "2.2 arg(wz)=arg w+arg z wrong for source example")
for marker in (
    "(Z) at (2.5,3.7)", "(P) at (1.52,5.44)",
    "end angle=55.954", "end angle=74.389",
    r"\draw[red!75!black,thick] (O)--(Z) (O)--(P) (Z)--(P)",
):
    check(marker in ch22, "2.2 paired argument figure not source-coherent: "+marker)
check(abs(theta_z-55.954)<1e-3 and abs(theta_p-74.389)<1e-3,
      "2.2 displayed argument arcs differ from exact complex point angles")

# Source printed p24 has a BLUE solid right triangle, dashed projections
# to both axes. The old Chinese drawing omitted all four projections.
for marker in (
    r"\draw[gray!70,dashed] (0,3.5)--(W) (0,1.3)--(Z)",
    r"\draw[gray!70,dashed] (W)--(2,0) (Z)--(4.7,0)",
    r"\draw[blue!75!black,thick] (W)--(2,1.3)--(Z)--cycle",
):
    check(marker in ch22, "2.2 right triangle source geometry changed: "+marker)
w,z,p=(2+3.5j),(4.7+1.3j),(2+1.3j)
check(abs((w-p).real)<1e-12 and abs((z-p).imag)<1e-12,
      "2.2 right-angle legs are not perpendicular")

# Concentric circles pass through w=(-1.4,4.7),z=(2,3)
# EXACTLY: 24.05 and 13 are squares of their respective radii.
check(abs(abs(-1.4+4.7j)**2-24.05)<1e-12,"2.2 outer radius incorrect")
check(abs(abs(2+3j)**2-13)<1e-12,"2.2 inner radius incorrect")
for marker in (
    r"\pgfmathsetmacro{\outerradius}{sqrt(24.05)}",
    r"\pgfmathsetmacro{\innerradius}{sqrt(13)}",
    r"\draw[red!75!black,very thick] (\innerradius,0)--(\outerradius,0)",
):
    check(marker in ch22, "2.2 circle radius or radial difference regressed: "+marker)

# Every point e^{2*pi*i*k/7} is a 7th root of 1; no duplicates.
roots = [cmath.exp(2j*math.pi*k/7) for k in range(7)]
check(max(abs(z**7-1) for z in roots) < 1e-12, "2.4 roots invalid")
check(min(abs(roots[i]-roots[j]) for i in range(7) for j in range(i)) > 0.86,
      "2.4 roots not all distinct")

# For z=0 the result is 1, even though adjacent-term ratios are undefined.
for z in (0j, 0.15 + .25j, -0.5j):
    partial = sum(z**n for n in range(100))
    check(abs(partial - 1/(1-z)) < 1e-12, "2.3 geometric series discrepancy")


# Original PDF p43 §2.3.4: the quotient law for convergent complex
# sequences only applies when the denominator limit L_2 is nonzero.
for marker in (
    "分母极限非零", r"$L_2\ne0$", r"$z_n/w_n\to L_1/L_2$",
):
    check(marker in ch23, "2.3.4 quotient-limit precondition lost: "+marker)
L1,L2 = 2+3j, 1-2j
for n in (100,1000,10000):
    zn = L1+(1-1j)/n
    wn = L2+(2+1j)/n
    check(abs(zn/wn-L1/L2)<10/n, "2.3.4 quotient limit test failed")

# Original PDF p45 §2.3.6: for distinct variables the correct object
# is a double sum, not an ordinary one-variable convolution alone.
for marker in (
    r"\sum_{j,k\ge0}a_jb_kz^jw^k",
    r"\sum_{n\ge0}\sum_{k=0}^n a_kb_{n-k}z^kw^{n-k}",
    r"\boxed{c_n=\sum_{k=0}^{n}a_kb_{n-k}",
):
    check(marker in ch23, "2.3.6 product indexed formula absent: "+marker)

seq_a=[1,2,-1,3]
seq_b=[2,-1,4]
coeff=[sum(seq_a[k]*seq_b[n-k] for k in range(len(seq_a))
           if 0<=n-k<len(seq_b))
       for n in range(len(seq_a)+len(seq_b)-1)]
for z in (0, .2+.3j, -.4j):
    left=sum(v*z**n for n,v in enumerate(coeff))
    right=sum(v*z**n for n,v in enumerate(seq_a))*sum(
        v*z**n for n,v in enumerate(seq_b))
    check(abs(left-right)<1e-12, "2.3.6 finite Cauchy coefficient regression")

z,w=.3+.2j,-.2+.1j
two_var=sum(z**j*w**k for j in range(32) for k in range(32))
check(abs(two_var-1/((1-z)*(1-w)))<1e-12,
      "2.3.6 bivariate absolutely convergent product regression")

# PDF p50 root schematic: retains the repetition w(n)=w(0),
# w(n+1)=w(1), the blue locus, red spokes and exactly 10 points
# in this explicitly named illustrative case.
for marker in (
    "此图以 $n=10$ 为例",
    r"$w(0)=w(n)$",
    r"$w(1)=w(n+1)$",
    r"\foreach \k in {0,...,9}",
    r"\foreach \k in {0,1,2,3,8,9}",
    r"\draw[blue!75!black,thick] (0,0) circle (2.2)",
):
    check(marker in ch23, "2.4.8 original root schematic regressed: "+marker)
roots=[cmath.exp(1j*math.radians(12+36*k)) for k in range(10)]
check(max(abs(roots[k]**10-cmath.exp(1j*math.radians(120)))
          for k in range(10))<1e-12,
      "2.4.8 displayed 10th roots do not have common 10th power")
check(min(abs(roots[k]-roots[j]) for k in range(10)
          for j in range(k))>0.61,
      "2.4.8 root points not equiangular and distinct")
for k in range(10):
    check(abs(roots[k]-roots[k%10])<1e-14, "root periodic indexing")
check(abs(roots[0]-roots[10%10])<1e-14
      and abs(roots[1]-roots[11%10])<1e-14,
      "2.4.8 periodic duplicate labels inconsistent")

# The stated de Moivre 7-angle polynomial is a true identity for
# both positive and negative angles; verify the precise coefficients.
for angle in (-3.2,-1.8,-.8,0,.9,1.4,3.2):
    c=math.cos(angle)
    check(abs(math.cos(7*angle)
              -(64*c**7-112*c**5+56*c**3-7*c))<4e-13,
          "2.4.5 cos(7theta) polynomial coefficients incorrect")

print("Chapter 2 source/zero-edge-case, TikZ multiplication and arithmetic checks: PASS")
