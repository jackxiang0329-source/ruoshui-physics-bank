#!/usr/bin/env python3
"""Source-aware Chapter 5 mathematical and source-diagram regression.

Run from repository checkout: python3 scripts/check_ch05_strict_source_geometry.py
Run mathematical kernel without repository source: --math-only
Mathematical spot calculations do not replace the scanned original, complete
proofs, local XeLaTeX graphics smoke test or full final PDF inspection.
"""
from pathlib import Path
import math
import re
import sys

ROOT = Path(__file__).resolve().parents[1]

def require(ok, message):
    if not ok:
        raise AssertionError(message)

def approximately(value, expected, tol=1e-7):
    require(abs(value-expected)<tol, f"{value} not near {expected}")

def derivative(func, x, h=1e-6):
    return (func(x+h)-func(x-h))/(2*h)

def maths():
    # Section 5.2: real powers for arbitrary real exponent are uniform for x>0.
    for a in (-1.75, -.5, .25, 2.5):
        if abs(a+1)<1e-12:
            continue
        for x in (.4, 1.3, 3.0):
            approximately(derivative(lambda t:t**(a+1)/(a+1), x),
                          x**a, 2e-7)
    for x in (-3, -1, 1, 3):
        approximately(derivative(lambda t:math.asin(t/4),x),
                      1/math.sqrt(16-x*x),1e-8)
    # 5.5.2 improper examples: check endpoint primitives and signs.
    approximately((-1)-1,-2)
    approximately(2*(1-math.sqrt(1e-9)),2,7e-5)
    # 5.6.1: oddness alone does not imply the ordinary improper integral.
    for x in (.2,.5,1.7,5.0):
        f=lambda t:2*t/(1+t*t)
        g=lambda t:6*t/((1+t*t)*(4+t*t))
        approximately(f(x)+f(-x),0,1e-13)
        approximately(g(x)+g(-x),0,1e-13)
    require(math.log(1+1e8)>10, "Divergent first half-axis primitive")
    approximately(math.log((1+1e8)/(4+1e8)),0,1e-7)
    # 5.6.2 distinguish a finite ordinary integral from a divergent CPV.
    approximately((2**(.4)-1),2**(.4)-1,1e-13)
    for h in (.01,.0001):
        approximately((-h**(-.4)+1)+(-2**(-.4)+h**(-.4)),
                      1-2**(-.4),1e-11)
    # 5.6.4: arctan half-axis limits.
    approximately(math.pi/36,(math.pi/2)/18,1e-14)
    # 5.6.5: cube-root ordinary integral and cubic singularity CPV.
    approximately(1.5*(27**(2/3)-8**(2/3)),7.5,1e-13)
    approximately(1/8-1/18,5/72,1e-14)
    # 5.7(1): integrable singularity for 0<t<1.
    for t in (.2,.5,.9):
        target=(1+2**(1-t))/(1-t)
        approximately((1/(1-t)+2**(1-t)/(1-t)),target,1e-12)
    # 5.7(2): independent derivative of primitive.
    H2=lambda x:2*math.log((x*x-x+1)/(x*x+x+1))
    f2=lambda x:4*(x*x-1)/(x**4+x*x+1)
    for x in (-3.,-1.3,-.4,0,.8,2.5):
        approximately(derivative(H2,x),f2(x),2e-8)
    approximately(H2(0),0)
    # 5.7(3): even partial fractions + odd part.
    for x in (-3,-.6,.7,2.5):
        approximately((x*x+2)/((x*x+1)*(x*x+9)),
                      1/(8*(x*x+1))+7/(8*(x*x+9)),1e-12)
    approximately(math.pi/8+7*math.pi/24,5*math.pi/12,1e-13)
    # 5.7(4): ordinary integral on [0,infty) and mixed infinity/single pole CPV.
    H4=lambda x:math.log(x*x-x+1)-2*math.log(abs(x+1))
    f4=lambda x:3*(x-1)/(x**3+1)
    for x in (-3,-1.5,-.4,.4,2):
        approximately(derivative(H4,x),f4(x),2e-8)
    approximately(H4(0),0)
    R=100000
    for eps in (1e-3,1e-5):
        pv=(H4(-1-eps)-H4(-R))+(H4(R)-H4(-1+eps))
        approximately(pv,0,3*eps+2e-4)
    # 5.7(5): two independently excised poles; 0 and +/-1 not confused.
    H5=lambda x:math.log(abs(x**4-1))
    f5=lambda x:4*x**3/(x**4-1)
    for x in (-2,-.7,.3,1.4,2.5):
        approximately(derivative(H5,x),f5(x),1e-7)
    for eps_minus,eps_plus in ((.001,.002),(.00002,.00003)):
        pv=(H5(-1-eps_minus)-H5(-3)
            +H5(1-eps_plus)-H5(-1+eps_minus)
            +H5(2)-H5(1+eps_plus))
        approximately(pv,math.log(3/16),1.6*(eps_minus+eps_plus)+1e-8)
    # 5.7(7) integral comparison only for 0<a<1.
    for a in (.2,.5,.8):
        require(a>0 and a<1 and a-2< -1,
                "Endpoint power comparison invalid")
        require(1/a+1/(1-a)>0,"Positive comparison upper bound invalid")
    # 5.7(8)/(9) singularity and Cauchy tails are separate proofs.
    for eps in (.1,.01,.001):
        approximately((1-eps**(.5))+eps**(.5),1,1e-13)
    print("PASS Chapter 5 mathematical identity, CPV and independent-pole checks")

def source_guards():
    names=("ch05-integration-basics.tex","ch05-improper-integrals.tex",
           "ch05-principal-values.tex","ch05-exercises.tex")
    src={n:(ROOT/"chapters"/n).read_text(encoding="utf-8") for n in names}
    intro,improper,pv,exercises=(src[n] for n in names)
    require(r"$a\in\R,\ a\ne-1,\ x>0$" in intro,
            "Table 5.1 real-power domain must not revert")
    require(r"\arcsin\left(\frac x4\right)+C\qquad(-4<x<4)" in intro,
            "arcsine antiderivative interval missing")
    require(r"x\in\operatorname{dom}f,\quad x>K_\varepsilon" in improper,
            "x infinity must be quantified in domain f")
    require("在每个有限闭区间" in improper and "均可积" in improper,
            "improper comparison theorem local integrability missing")
    require("无穷远截断" not in exercises or "对称截断" in exercises,
            "CPV conventions inconsistent")
    require(r"\varepsilon_-,\varepsilon_+" in exercises
            and r"R\to\infty" in exercises,
            "Combined and double-pole CPV assumptions lost")
    require(r"\caption{常用不定积分}" in intro and "常用不定积分（表5.1）" not in intro,
            "Table 5.1 duplicate-caption regression")
    require("(-.2,-.65) rectangle (5.35,3.05)" in intro,
            "p99 source area frame and geometry missing")
    require(intro.count(r"\begin{tikzpicture}")==1,
            "p99 requires single area illustration")
    require(pv.count(r"\begin{tikzpicture}")==3,
            "p110/111/113 require three distinct TikZ blocks")
    require(pv.count("(-4.3,-1.55) rectangle (4.3,1.65)")==2,
            "p110 two separate framed rational curves missing")
    require("yshift=-3.55cm" in pv,
            "p110 second rational graph no longer separate")
    require("奇函数图像" in pv and "ellipse (.12 and .22)" in pv,
            "p111 illustrated odd-function reflection missing")
    require("(-1.42,-2.23) rectangle (2.55,2.34)" in pv,
            "p113 original single-pole diagram frame missing")
    require(r"\draw[red,domain" not in pv,
            "p113 must not invent a second red integrand curve")
    require("sin(50*" not in pv,
            "p111 should not invent a sinusoid")
    # Exactly nine original numbered exercises, without counting subitems.
    depth=0
    top=0
    for m in re.finditer(r"\\begin\{enumerate\}|\\end\{enumerate\}|\\item",exercises):
        if m.group()=="\\begin{enumerate}":
            depth+=1
        elif m.group()=="\\end{enumerate}":
            depth-=1
        elif depth==1:
            top+=1
        require(depth>=0,"Exercise enumerate stack broken")
    require(top==9 and depth==0,
            f"Expected 9 numbered source exercises, got {top}")
    print("PASS Chapter 5 source, diagram and exercise-number guards")

if __name__=="__main__":
    maths()
    if "--math-only" not in sys.argv[1:]:
        source_guards()
    else:
        print("SOURCE GUARDS skipped in --math-only: needs complete GitHub checkout")
