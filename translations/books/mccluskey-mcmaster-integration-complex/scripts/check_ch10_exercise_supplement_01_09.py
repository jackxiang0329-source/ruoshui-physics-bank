#!/usr/bin/env python3
"""Independent numeric regression for the separately labelled editorial solutions 1–9.

All eight integral tests below use plain Python and composite Simpson
quadrature; infinite ranges are mapped with x=tan(t). Endpoint limits
are computed analytically, not forced to zero. This is not proof of the
formulae; proof text is in supplements/ch10-exercises-01-09-solutions.tex.
"""
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
TEX=(ROOT/"supplements/ch10-exercises-01-09-solutions.tex").read_text(encoding="utf8")
ORIG=(ROOT/"chapters/ch10-exercises.tex").read_text(encoding="utf8")
MAIN=(ROOT/"main.tex").read_text(encoding="utf8")
assert TEX.count(r"\section*{第")==9, "supplement must contain exactly nine solved items"
assert ORIG.count(r"\item ")==18, "original chapter exercise numbering changed"
assert r"\input{chapters/ch10-exercises}" in MAIN
assert "译者补充（非原著答案）" in TEX, "editorial solutions must not impersonate original content"
for result in (
    r"\frac{2\pi}{15}", r"\frac16\arctan\frac32",
    r"\frac\pi3", r"\frac{5\pi}{12}",
    r"\frac{7\pi}{27\sqrt2}",
    r"\frac\pi{4e}(\cos1+\sin1)",
    r"\frac{\pi}{2a^3}(1+an)e^{-an}",
):
    assert result in TEX, f"missing solution expression: {result}"


def simpson(fn,a,b,n=12000):
    assert n%2==0
    h=(b-a)/n
    return h/3*(fn(a)+fn(b)+sum((4 if k%2 else 2)*fn(a+k*h)
                                 for k in range(1,n)))


def infinite(fn,whole=False,endpoint=0.0,n=16000):
    """Substitute x=tan(t); supply correct endpoint limit after Jacobian."""
    def transformed(t):
        if abs(abs(t)-math.pi/2)<1e-13:
            return endpoint
        x=math.tan(t)
        return fn(x)*(1+x*x)
    return simpson(transformed, -math.pi/2 if whole else 0.0,
                   math.pi/2,n)


tests=[
    ("2",simpson(lambda x:1/(17+8*math.cos(x)),0,2*math.pi),2*math.pi/15,1e-11),
    ("3",simpson(lambda x:1/(13-5*math.sin(x)),0,math.pi/2),math.atan(1.5)/6,1e-11),
    ("4",simpson(lambda x:1/(7+3*math.cos(x)-2*math.sin(x)),0,2*math.pi),math.pi/3,1e-11),
    ("5",infinite(lambda x:(x*x-x+2)/((x*x+1)*(x*x+9)),True,endpoint=1.0),5*math.pi/12,2e-5),
    ("6",infinite(lambda x:(x*x+5)/(x**4+81),endpoint=1.0),7*math.pi/(27*math.sqrt(2)),2e-5),
    ("7",infinite(lambda x:math.cos(x)/(x**4+4),True),math.pi/(4*math.e)*(math.cos(1)+math.sin(1)),3e-6),
    ("8",infinite(lambda x:math.cos(x)/((x*x+1)*(x*x+2)*(x*x+3))),math.pi/2*(math.exp(-1)/2-math.exp(-math.sqrt(2))/math.sqrt(2)+math.exp(-math.sqrt(3))/(2*math.sqrt(3))),3e-8),
    ("9",infinite(lambda x:math.cos(2*x)/(x*x+4)**2,True),math.pi/16*5*math.exp(-4),3e-6),
]
for number,got,expected,tol in tests:
    assert abs(got-expected)<tol, (
        f"Chapter 10 exercise {number}: {got} != {expected}, tolerance {tol}")
print("PASS original chapter 10 has 18 exercises and separate supplement solves 1–9")
print("PASS 8 independently integrated examples; 1st is an absolute-convergence proof")
