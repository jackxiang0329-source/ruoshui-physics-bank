#!/usr/bin/env python3
"""Original PDF pp65-70: keyhole branch, residues, merged-pole limits.

Runs independently with the Python standard library, including a second
real-variable numerical quadrature rather than testing the same residue code.
"""
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
tex=(ROOT/"chapters/ch03-01-halfline-a.tex").read_text(encoding="utf-8")

def simpson(f,lo,hi,n=40000):
    assert n%2==0
    h=(hi-lo)/n
    return h/3*(f(lo)+f(hi)
      +4*sum(f(lo+(2*k-1)*h) for k in range(1,n//2+1))
      +2*sum(f(lo+2*k*h) for k in range(1,n//2)))

def numeric_integral(alpha,beta):
    # x=e^t, avoid overflow at +/-90, positive denominator for |beta|<1.
    cosbeta=math.cos(math.pi*beta)
    def integrand(t):
        if t>=0:
            q=math.exp(-t)
            return math.exp((alpha-1)*t)/(1+2*cosbeta*q+q*q)
        q=math.exp(t)
        return math.exp((alpha+1)*t)/(1+2*cosbeta*q+q*q)
    return simpson(integrand,-90,90)

def formula(alpha,beta):
    if alpha==0 and beta==0:return 1.
    if alpha==0:return math.pi*beta/math.sin(math.pi*beta)
    if beta==0:return math.pi*alpha/math.sin(math.pi*alpha)
    return math.pi*math.sin(math.pi*alpha*beta)/(
        math.sin(math.pi*alpha)*math.sin(math.pi*beta))

for alpha,beta in [(0,.4),(.5,0),(.3,.25),(-.4,.6),(0,0)]:
    lhs=numeric_integral(alpha,beta)
    rhs=formula(alpha,beta)
    assert abs(lhs-rhs)<1e-9,(alpha,beta,lhs,rhs)

for i in range(1,37):
    tag=rf"\tag{{3.{i}}}\label{{eq:3.{i}}}"
    assert tex.count(tag)==1,tag

for important in (
    "二阶极点","连续延拓","正实轴的割开区域",
    r"I(0,\beta)",r"I(\alpha,0)",r"I(0,0)=1",
    r"\lim_{\varepsilon\to0^+}\lim_{R\to\infty}",
    r"\frac{i\pi/3}{3\e^{2i\pi/3}}",
    r"\frac{i\pi}{3\e^{2i\pi}}",
    r"\frac{5i\pi/3}{3\e^{10i\pi/3}}",
):
    assert important in tex,important

for num in (19,21,23):
    marker=rf"\tag{{3.{num}}}\label{{eq:3.{num}}}"
    display=tex[:tex.index(marker)].rsplit(r"\begin{equation}",1)[-1]
    assert not display.strip().startswith("="),(num,display)
print("PASS original PDF65-70: 36 equations, branch limits, "
      "double-pole edge and all four numerical integral regimes")
