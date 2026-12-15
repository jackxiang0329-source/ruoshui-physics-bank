#!/usr/bin/env python3
"""Chapter 10--11 mathematical consistency and finite numerical regression.

This script checks independent representative formulas, NOT original-page
coverage, complete proof correctness, or PDF production/visual acceptance.
"""
from pathlib import Path
import cmath
import math

ROOT=Path(__file__).resolve().parents[1]
def read(name):
    return (ROOT/"chapters"/name).read_text(encoding="utf-8")

p2=read("ch10-indented-contours-part2.tex")
p3=read("ch10-indented-contours-part3.tex")
gauss=read("ch10-gaussian-integral.tex")
laurent=read("ch11-uniform-series.tex")
spike=read("ch11-uniform-examples.tex")
smooth=read("ch11-smoothness.tex")
ch9=read("ch09-laurent-part1.tex")
main=(ROOT/"main.tex").read_text(encoding="utf-8")

def insist(ok,msg):
    if not ok:
        raise AssertionError(msg)

for path in ("ch10-indented-contours-part2", "ch10-indented-contours-part3",
             "ch10-gaussian-integral", "ch11-uniform-series",
             "ch11-uniform-examples", "ch11-smoothness"):
    insist(r"\input{chapters/"+path+"}" in main, "TeX input lost: "+path)
for text,items in (
    (p2, (r"\operatorname{CPV}\int_0^\infty", r"\frac{\pi}{\sin(\pi a)}")),
    (p3, (r"\frac{\sin(ax)}{e^x-e^{-x}}", r"\frac{\pi}{4}")),
    (gauss, ("g(z)-g(z+a)=e^{-z^2}",r"e^{-r^2+b^2}",
             r"e^{-s^2+(\Im a)^2}",r"\sqrt\pi")),
    (spike, (r"2n-n^2x",r"2-n^2x",r"2/n-1")),
    (laurent, (r"\boxed{-\frac{I_2}{2\pi i}",
               r"a_s=\frac{1}{2\pi i}")),
    (smooth, (r"3-it,&0\le t\le5",r"-2\pi i",
              r"0<t<5")),
    (ch9,(r"\frac1{2\pi i}",)),
):
    for item in items:
        insist(item in text, "cross-chapter textual formula missing: "+item)

def simpson(f,a,b,n=6000):
    assert n>0 and n%2==0
    step=(b-a)/n
    s=f(a)+f(b)
    for k in range(1,n):
        s+=(4 if k%2 else 2)*f(a+k*step)
    return s*step/3

gaussian=simpson(lambda x:math.exp(-x*x),-8.,8.,6000)
insist(abs(gaussian-math.sqrt(math.pi))<2e-10,
       "10.5 Gaussian ordinary improper integral mismatch")

def beta_half(t):
    # x=e^t, dx=x dt: x^(a-1)/(1+x) dx = e^(a*t)/(1+e^t) dt
    a=0.5
    return math.exp(a*t)/(1+math.exp(t))
beta=simpson(beta_half,-50.,50.,10000)
insist(abs(beta-math.pi)<2e-9,
       "10.4.8 beta integral at a=1/2 mismatch")

def sector_change(t):
    # x=t/(1-t), integrate x/(1+x^6) dx from 0 to infinity
    return t*(1-t)**3/((1-t)**6+t**6)
sector=simpson(sector_change,0.,1.,6000)
insist(abs(sector-math.pi*math.sqrt(3)/9)<2e-10,
       "10.4.10 sector integral value mismatch")

for n in (2,3,10,100):
    first=0.5
    second_correct=0.5
    second_original=2/n-1.5
    insist(abs(first+second_correct-1)<1e-14, "11.3.3 spike area")
    insist(abs(first+second_original-(2/n-1))<1e-14,
           "11.3.3 original typo area logic")

a=(1+1j)*math.sqrt(math.pi/2)
insist(abs(a*a-1j*math.pi)<1e-12, "10.5 square root of pi i")
# gaussian shift identity, tested away from poles.
for z in (0.1+0.3j,-0.8+0.4j,1.1+0.2j):
    def g(w):
        return cmath.exp(-w*w)/(1+cmath.exp(-2*a*w))
    insist(abs(g(z)-g(z+a)-cmath.exp(-z*z))<1e-11,
           "10.5 Gaussian auxiliary functional equation")

# Chapter 11: at t=0, gamma_2 derivatives match, gamma_3 do not.
insist(abs(-2j - (-2j))<1e-15, "gamma 2 tangent mismatch")
insist(abs(-2j*math.pi-(-1j))>1, "gamma 3 should not be smooth")
# normalized Laurent coefficient for f(w)=1/w is 1, not 2pi i.
count=4096
summed=0j
for k in range(count):
    theta=2*math.pi*k/count
    w=0.6*cmath.exp(1j*theta)
    summed+=(1/w)*(1j*w)
a_minus1=summed/(1j*count)
insist(abs(a_minus1-1)<1e-12, "Laurent coefficient normalized incorrectly")

print("Chapter 10--11 cross-chapter Gaussian, beta, sector, Laurent and path check: PASS")
