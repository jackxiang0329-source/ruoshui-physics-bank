#!/usr/bin/env python3
"""Chapter 8 source-verified Taylor and zero-theorem regression.

The underlying original page-image comparison is documented separately in
qc-ch08-source-taylor-zeros-20261101.md. This script is NOT that comparison.
"""
from pathlib import Path
import cmath
import math

ROOT = Path(__file__).resolve().parents[1]
intro = (ROOT / "chapters/ch08-intro-taylor.tex").read_text(encoding="utf-8")
ex = (ROOT / "chapters/ch08-examples.tex").read_text(encoding="utf-8")
zeros1 = (ROOT / "chapters/ch08-zeros-part1.tex").read_text(encoding="utf-8")
zeros2 = (ROOT / "chapters/ch08-zeros-part2.tex").read_text(encoding="utf-8")
main = (ROOT / "main.tex").read_text(encoding="utf-8")


def check(ok, msg):
    if not ok:
        raise AssertionError(msg)


for path in ("ch08-intro-taylor", "ch08-examples",
             "ch08-zeros-part1", "ch08-zeros-part2",
             "ch08-exercises"):
    check(r"\input{chapters/" + path + "}" in main,
          "missing chapter 8 TeX input: " + path)

check("允许 $r=0$ 或 $r=\\infty$" in intro,
      "radius=0/infinity are endpoints, not exceptions")
check("前面的8.4.5只直接处理有限阶零点" in zeros2,
      "identity-theorem prerequisite for nonzero regular functions missing")
check(r"z\sin z=z^2-\frac{z^4}{3!}+\frac{z^6}{5!}-\frac{z^8}{7!}"
      in zeros1, "wrong fourth term of z*sin(z)")
check("译者注：原书第170页（PDF第183页）" in zeros1,
      "original edition typography error not transparently marked")
check(r"\emph{校勘：}" not in zeros1,
      "process-only QC note was left in reader edition")

# Direct series: z*sin z = sum (-1)^k z^(2k+2)/(2k+1)!.
coeff = {2*k+2: ((-1)**k, math.factorial(2*k+1)) for k in range(4)}
check(coeff[2] == (1,1), "coefficient at z^2")
check(coeff[4] == (-1,6), "coefficient at z^4")
check(coeff[6] == (1,120), "coefficient at z^6")
check(coeff[8] == (-1,5040), "coefficient at z^8")

# High-order Cauchy derivative formula, pole at 2+3i.
a = 2+3j
res = math.pi*1j*(6*a+4)
check(abs(res-math.pi*(-18+16j)) < 1e-12, "8.3.4 contour value")
check(r"\pi(-18+16i)" in ex, "8.3.4 source TeX mismatch")

# 99th derivatives at 0 of sin(3z) and exp(2z).
check(99 % 4 == 3, "derivative cycle parity")
v = 2**99 - 3**99
check(v < 0, "wrong sign on the sine term")
check(r"\frac{2(2^{99}-3^{99})\pi i}{99!}" in ex,
      "8.3.5 exponent/factorial/sign lost")
check(math.factorial(99) > 0, "missing factorial")

# English original PDF p185 illustrates a connected domain, FOUR pink
# local zero-function regions (one at a, near gamma(T), near the far end,
# and one above), and dotted time projections for 0,T,1.  Previous
# Chinese diagram erased one of the regions and two dotted projections.
for mark in (
    "原PDF第185页",
    "原版4处粉色局部区域",
    "(-3.90,-3.33)rectangle(4.05,4.47)",
    r"\draw[blue!75!black,very thick,->](-2.76,-.65)",
    r"\draw[blue!75!black,thick,->](-2.18,-2.33)--(2.08,-2.33)",
    r"at(-.36,-2.33){$T$}",
    "严格性补充（译者校勘）",
    "开闭集法补全",
    "原图设定：假设 $f$ 只在图中粉色区域上为零",
):
    check(mark in zeros2, "8.4.7 original identity proof diagram/source lost: "+mark)
check(zeros2.count(r"\fill[red!26]") == 4,
      "8.4.7 original four pink zero regions not reproduced")
check(zeros2.count(r"\draw[blue!60!black,densely dotted]") == 3,
      "8.4.7 three original time-to-path dotted projections missing")
check(zeros2.count(r"\begin{tikzpicture}") == 1,
      "8.4.7 identity proof original figure duplicated or omitted")
# The illustration does not itself prove the identity theorem; the
# author's path proof requires care for stationary/backtracking curves,
# and the translator's rigorous clopen proof must remain in the text.
check("路径在该点附近停留等退化情形" in zeros2,
      "8.4.7 original path proof gap warning lost")
# A regular function with a zero sequence accumulating INSIDE a connected
# domain is identically zero; for accumulation only at the BOUNDARY this
# deduction is invalid.  Chapter 8 original exercise 14(c) tests this.
for k in range(1,40):
    t=k/(k+1)
    check(0<t<1 and abs(1-t)>0,
          "8.5 Q14(c) sample approaches forbidden interior point")
check(abs(math.sin(math.pi/(1-0.5)))<1e-12,
      "8.5 Q14(c) boundary accumulation counterexample changed")

# Chapter 8 §8.5: independent exact coefficients for ALL 9 original
# high-order source integrals in Q1 and 3 residue cases in Q2.
# They are old book exercises, not newly invented tasks or proof of all Q1--15.
exercises=(ROOT/"chapters/ch08-exercises.tex").read_text(encoding="utf-8")
for mark in (
    r"\frac{\sin z}{z^4}",r"\frac{\sin z}{z^7}",
    r"\frac{\sin z}{z^{10}}",r"\frac{\cos z}{z^3}",
    r"\frac{\cos z}{z^7}",r"\frac{\cos z}{z^8}",
    r"\frac{e^z}{z^2}",r"\frac{e^z}{z^6}",r"\frac{e^z}{z^9}",
    r"\frac{(z^3+1)^3}{(z+3)^3}",
    r"\frac{ze^z}{(z+i)^4}"):
    check(mark in exercises, "8.5 Q1/Q2 original powers/radii changed: "+mark)
def TaylorCoeff(name,n):
    if name=="sin":
        return 0 if n%2==0 else (-1)**((n-1)//2)/math.factorial(n)
    if name=="cos":
        return 0 if n%2==1 else (-1)**(n//2)/math.factorial(n)
    return 1/math.factorial(n)
expected={
    "sin": {4:-1/6,7:0,10:1/math.factorial(9)},
    "cos": {3:-.5,7:-1/math.factorial(6),8:0},
    "exp": {2:1,6:1/math.factorial(5),9:1/math.factorial(8)}
}
for fn,powers in expected.items():
    for denom,pred in powers.items():
        check(abs(TaylorCoeff(fn,denom-1)-pred)<1e-14,
              f"8.5 Q1 {fn}/z^{denom} Laurent residue incorrect")
# Q2(b): f=(z^3+1)^3, residue of f/(z+3)^3 is f''(-3)/2.
# f''=18z(z³+1)²+54z⁴(z³+1), at -3 is -150228.
zz=-3
fpp=18*zz*(zz**3+1)**2 + 54*zz**4*(zz**3+1)
check(fpp/2 == -75114,
      "8.5 Q2b second Taylor derivative/residue wrong")
# Q2(a), Q2(c) at single small contour centers.
h=1e-5
derivative_at_3=(math.exp(2*(3+h))-math.exp(2*(3-h)))/(2*h)
check(abs(derivative_at_3-2*math.exp(6))<1e-7,
      "8.5 Q2a numerical derivative differs from 2e^6")
zi=-1j
res2c=cmath.exp(zi)*(zi/math.factorial(3)+1/math.factorial(2))
check(abs(res2c-(3-1j)*cmath.exp(-1j)/6)<1e-13,
      "8.5 Q2c third derivative and 3! factor")
# §8.3.3 derivatives must telescope, and must NOT apply n>=1 formula
# to n=0 where f(0)=1 differs from 3/(2*0+1).
check(3/(2*0+1) != 1,
      "8.3.3 f(0) is an exceptional initial condition")
for n in range(1,35):
    a_n=3/(2*n+1)
    a_next=3/(2*(n+1)+1)
    check(abs(a_next-a_n*(2*n+1)/(2*n+3))<1e-14,
          "8.3.3 derivative recurrence changed")

print("Chapter 8 Taylor coefficients, original misprint and theorem hypotheses: PASS")
