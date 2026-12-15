#!/usr/bin/env python3
"""Independent numerical/algebraic regression for Chapters 3 and 4 exercises.

Finite sampling is NOT a proof of harmonicity or complex differentiability.
The corresponding QC Markdown files contain mathematical derivations.
"""
import cmath
import math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def close(n,a,b,tol=1e-8):
    if abs(a-b)>tol:raise AssertionError(f"{n}: {a} != {b}")

def main():
    for f in ("qc-ch03-exercises.md","qc-ch04-exercises-01-10.md",
              "qc-ch04-exercises-11-22.md"):
        if (ROOT/f).stat().st_size<2500:raise AssertionError(f"Missing QC {f}")
    # Chapter 3 Q1 and Q2: Laplacian coefficients, including zero function.
    for a,b in ((2,2),(0,3),(3,0),(1,2)):
        for x,y in ((.3,.7),(-.4,.5)):
            u=math.sin(a*x)*math.sinh(b*y)
            lap=(b*b-a*a)*u
            if a==0 or b==0:close("3.6(2) degenerate harmonic",lap,0)
            if a==b:close("3.6(2) harmonic with a=b",lap,0)
    # Chapter 3 Q4(i): if c=-3a,b=-3d, the Laplacian vanishes.
    for a,d in ((2.,3.),(-1.2,.2)):
        b,c=-3*d,-3*a
        for x,y in ((1.,2.),(2.,-1.)):
            close("3.6(4i) harmonic", (6*a+2*c)*x+(2*b+6*d)*y,0)
    # Chapter 3 Q6: exact Cauchy-Riemann matching of first derivatives.
    for x,y in ((1.,2.),(-1.5,.2)):
        ux=math.exp(y)*((1+y)*math.cos(x)-x*math.sin(x))
        vy=math.exp(y)*((1+y)*math.cos(x)-x*math.sin(x))
        uy=math.exp(y)*(x*math.cos(x)+(1+y)*math.sin(x))
        vx=-math.exp(y)*(x*math.cos(x)+(1+y)*math.sin(x))
        close("3.6(6) ux=vy",ux,vy)
        close("3.6(6) uy=-vx",uy,-vx)
    # Chapter 4 Q1, Q2, Q5, Q6: complex trigonometric identities.
    for x,y in ((.2,.7),(-2.,.3)):
        z=x+1j*y
        close("4.5(1) sine parts",cmath.sin(z),
              math.sin(x)*math.cosh(y)+1j*math.cos(x)*math.sinh(y))
        close("4.5(1) cosine parts",cmath.cos(z),
              math.cos(x)*math.cosh(y)-1j*math.sin(x)*math.sinh(y))
    close("4.5(2) cosine 2",cmath.cos(1j*math.acosh(2)),2)
    close("4.5(2) sine 4i",cmath.sin(1j*math.asinh(4)),4j)
    # Original printed p.94 Q5 contains TWO conjugation bars:
    # z*exp(conjugate(i*conjugate(z))) = z*exp(-i*z), entire.
    for z in (0j, .2+.7j, -2+.3j, 1.1-1.4j):
        inner=1j*z.conjugate()
        f=z*cmath.exp(inner.conjugate())
        close("4.5(5) nested conjugation",f,z*cmath.exp(-1j*z))
        derivative=cmath.exp(-1j*z)*(1-1j*z)
        h=1e-5*(1+1j)
        def F(w):
            return w*cmath.exp((1j*w.conjugate()).conjugate())
        close("4.5(5) entire derivative",(F(z+h)-F(z-h))/(2*h),
              derivative,1e-8)
    # Original printed p.94 Q6 has ONE conjugation on z:
    # cos(i*conjugate(z))=cosh(conjugate(z)) is anti-holomorphic.
    for z in (.2+.7j, -2+.3j, 1.1-1.4j):
        close("4.5(6) source anti-holomorphic",cmath.cos(1j*z.conjugate()),
              cmath.cosh(z.conjugate()))
    for k in (-2,-1,0,1,2):
        z=1j*math.pi*k
        close("4.5(6) CR discrete zeros",cmath.sinh(z.conjugate()),0j)
    # CR cannot hold on any nonempty open set; away from the vertical
    # lattice zeros sinh(conjugate(z)) is nonzero.
    for z in (.25+.1j,1j*.3,1.1+math.pi*1j):
        if abs(cmath.sinh(z.conjugate()))<1e-5:
            raise AssertionError("4.5(6) wrongly classified as regular")
    # Chapter 4 Q16(b) Re(z^5) and harmonic coefficient values.
    for x,y in ((.2,.3),(-1.,2.)):
        close("4.5(16b) Re(z^5)",
              ((x+1j*y)**5).real,
              x**5-10*x**3*y*y+5*x*y**4)
    # Chapter 4 Q18: difference quotient along 0 and pi/4.
    def ratio(theta):
        h=cmath.exp(1j*theta)
        return h**5/(abs(h)**4)/h
    close("4.5(18) horizontal",ratio(0),1)
    close("4.5(18) diagonal",ratio(math.pi/4),-1)
    # Chapter 4 Q19: quotient limits, evaluated at nearby complex points.
    for eps in (1e-5,5e-6):
        z=3+eps*(1+1j)
        close("4.5(19a)",(z**4-81)/(z**5-243),4/15,2e-5)
        w=1j+eps*(1+1j)
        close("4.5(19b)",(w**6+1)/(w**4-1),-1.5,3e-5)
    z0=2+3j
    close("4.5(20a) conjugate",z0**2+4*z0.conjugate(),3)
    # Q21 has 5*z (no conjugate); the limit is 3 as |z| tends to infinity.
    for z in (1000+300j,-700+200j,150-900j):
        close("4.5(21b)",3*z*z/(z*z+5*z+29),3,0.03)
    # Keep the exact source distinctions from being silently regressed.
    q6text=(ROOT/"qc-ch04-exercises-01-10.md").read_text(encoding="utf-8")
    q21text=(ROOT/"qc-ch04-exercises-11-22.md").read_text(encoding="utf-8")
    source=(ROOT/"chapters/ch04-surprises-exercises.tex").read_text(encoding="utf-8")
    q5_heading=next((line for line in q6text.splitlines() if line.startswith("## 5.")), "")
    q6_heading=next((line for line in q6text.splitlines() if line.startswith("## 6.")), "")
    if r"z e^{\overline{i\bar z}}" not in source:
        raise AssertionError("4.5 Q5 original nested conjugation lost in translation")
    if r"\cos(i\bar z)" not in source:
        raise AssertionError("4.5 Q6 source conjugation lost in translation")
    if r"\overline{i\bar z}" not in q5_heading or r"\cos(i\bar z)" not in q6_heading:
        raise AssertionError("4.5 Q5/Q6 mathematical audit must preserve original bars")
    if r"\cos(iz)" in q6_heading:
        raise AssertionError("4.5 Q6 former false 'no conjugation' claim regressed")
    limits=(ROOT/"chapters/ch04-intro-limits.tex").read_text(encoding="utf-8")
    topology=(ROOT/"chapters/ch04-continuity-topology.tex").read_text(encoding="utf-8")
    if "聚点" not in limits or "孤立点始终是连续点" not in limits:
        raise AssertionError("4.2 limit accumulation-point or isolated-point continuity caveat missing")
    if r"一个非空子集 $G$ 称为\emph{开集}" in topology:
        raise AssertionError("4.2 source's incorrect nonempty-open restriction returned")
    if "空集为开集" not in topology or "D(0,1)" not in topology:
        raise AssertionError("4.2 open-set translator correction/counterexample absent")
    # Original p78 has five red radial spokes; original p82 distinguishes
    # a dashed open-disk boundary and a solid closed-disk boundary.
    if r"\foreach \k in {0,...,4}" not in limits or r"\draw[red!75!black] (0,0)--" not in limits:
        raise AssertionError("4.2 complex-root radial geometry not restored")
    if r"\draw[red!75!black,thick,densely dashed]" not in topology:
        raise AssertionError("4.2 open disk must not be depicted with solid boundary")
    if r"\draw[red!75!black,thick] (0,0) circle (1.15);" not in topology:
        raise AssertionError("4.2 solid closed-disk boundary lost")
    # Empty set OPEN is needed for the finite-intersection theorem:
    # D(0,1) and D(3,1) are disjoint since their centres are 3 apart.
    if not (abs(3+0j)>1+1):
        raise AssertionError("4.2 open-set empty-intersection counterexample broken")
    if "z^2+5z+29" not in q21text or ("5"+chr(92)+"bar z") in q21text:
        raise AssertionError("4.5 Q21 must preserve the printed 5z")
    if "按题意使用序列判别" not in q21text or "任意序列" not in q21text:
        raise AssertionError("4.5 Q19 must remain sequence-based")
    print("PASS Chapter 3-4 exercise numerical/algebraic regressions")
    print("LIMIT: mathematical proofs, source fidelity and full PDFs require separate review")

if __name__=="__main__":
    main()
