#!/usr/bin/env python3
"""Chapter 10 independent editorial solutions 10-18: numeric and source checks.

Pure Python standard library. Principal-value checks pair singular points
before integration, rather than naively integrating across their poles.
"""
import cmath
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SRC=(ROOT/"supplements/ch10-exercises-10-18-solutions.tex").read_text(encoding="utf8")
FIRST=(ROOT/"supplements/ch10-exercises-01-09-solutions.tex").read_text(encoding="utf8")
ORIG=(ROOT/"chapters/ch10-exercises.tex").read_text(encoding="utf8")
assert SRC.count(r"\section*{第")==9 and FIRST.count(r"\section*{第")==9
assert ORIG.count(r"\item ")==18
assert "译者补充（非原著答案）" in SRC and "非原著答案" in FIRST
for value in (
    r"2e^{-1}\cos\sqrt3+e^{-2}",
    r"\pi e^{-3}(\sin6-2\cos6)",
    r"\frac\pi4(e^{-1}-\cos1)",
    r"=0.}",
    r"=-\frac\pi{14}",
    r"\frac{3\pi(13\sqrt3-18)}{1586}",
    r"\frac\pi{2\cosh(\pi/2)}",
    r"\frac{\pi^2}{4}",
    r"\frac{\sqrt{3\pi}}4",
):
    assert value in SRC, f"missing derived original exercise answer: {value}"


def simpson(f,a,b,n=20000):
    assert n%2==0
    h=(b-a)/n
    return h/3*(f(a)+f(b)+sum((4 if i%2 else 2)*f(a+h*i)
                                 for i in range(1,n)))


# 10: three upper half-plane roots of z^6+64.
poles=(math.sqrt(3)+1j,2j,-math.sqrt(3)+1j)
res10=(2*math.pi*1j/6*sum((cmath.exp(1j*z) for z in poles),0j)).imag
ex10=math.pi/3*(2*math.exp(-1)*math.cos(math.sqrt(3))+math.exp(-2))
assert abs(res10-ex10)<1e-13

# 11: real and imaginary Fourier transforms follow independently from the pole.
res11=math.pi*math.exp(-3)*cmath.exp(-6j)*(-2+1j)
ex11=math.pi*math.exp(-3)*(
    math.sin(6)-2*math.cos(6)
    +1j*(math.cos(6)+2*math.sin(6)))
assert abs(res11-ex11)<1e-13

# 12: pair both sides of the real singularity x=1 exactly.
def f12(x): return x*math.sin(x)/(1-x**4)
def paired12(t):
    if t==0:
        return math.sin(1)/4-math.cos(1)/2
    return f12(1-t)+f12(1+t)
got12=simpson(paired12,0,1,40000)+simpson(f12,2,300,100000)
ex12=math.pi/4*(math.exp(-1)-math.cos(1))
assert abs(got12-ex12)<2e-5, f"12: {got12} != {ex12}"

# 13: Fourier identities reduce a conditionally convergent value to zero.
ex13=math.pi*math.exp(-2)/2-4*math.pi*math.exp(-2)/8
assert abs(ex13)<1e-14

# 14: rational partial fractions and two real-axis principal-value poles.
for x in (0,1.1,3,5,10,13):
    lhs=x*x/(2401-x**4)
    rhs=.5*(1/(49-x*x)-1/(49+x*x))
    assert abs(lhs-rhs)<2e-14
ex14=-math.pi/14

# 15: symmetrically pair both sides of pole 2 before quadrature.
def f15(x): return x/((x**3-8)*(x*x+9))
def paired15(t):
    if t==0:
        return -4/507  # exact finite limit, twice constant Laurent term
    return f15(2-t)+f15(2+t)
got15=simpson(paired15,0,300,180000)
ex15=3*math.pi*(13*math.sqrt(3)-18)/1586
assert abs(got15-ex15)<1e-7, f"15: {got15} != {ex15}"

# 16: ordinary absolutely convergent Fourier transform of sech.
def f16(x): return math.cos(x)/math.cosh(x)
got16=simpson(f16,0,30)
ex16=math.pi/(2*math.cosh(math.pi/2))
assert abs(got16-ex16)<1e-10

# 17: x/(2sinh x) is continuous at zero, not a true PV singularity.
def f17(x): return x/math.sinh(x) if x else 1.
got17=simpson(f17,0,30)
ex17=math.pi**2/4
assert abs(got17-ex17)<1e-10

# 18: rotation of Gaussian sector with absolute convergence.
def f18(t): return math.exp(-t*t/2)*math.cos(math.sqrt(3)*t*t/2)
got18=simpson(f18,0,12)
ex18=math.sqrt(3*math.pi)/4
assert abs(got18-ex18)<1e-10

print("PASS Chapter 10 all 18 editorial solutions/source markers")
print("PASS residue checks 10-11, CPV paired checks 12 and 15,")
print("     partial fractions 14, Fourier/Gaussian checks 13, 16-18")
