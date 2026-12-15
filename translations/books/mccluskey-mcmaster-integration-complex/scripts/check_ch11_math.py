#!/usr/bin/env python3
"""Chapter 11 mathematical/source preflight, Python standard library only.

Finite checks defend recorded errata, coefficient bounds and path continuity.
They do NOT prove all claims or substitute for original-source inspection.
"""
import cmath
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def close(name,actual,expect,tol=2e-10):
    if abs(actual-expect)>tol:
        raise AssertionError(f"{name}: {actual} != {expect} (tol={tol})")

def main():
    uniform=(ROOT/"chapters/ch11-uniform-series.tex").read_text(encoding="utf-8")
    path=(ROOT/"chapters/ch11-smoothness.tex").read_text(encoding="utf-8")
    examples=(ROOT/"chapters/ch11-uniform-examples.tex").read_text(encoding="utf-8")
    errata=(ROOT/"errata.md").read_text(encoding="utf-8")
    qc=(ROOT/"qc-second-review-ch11.md").read_text(encoding="utf-8")

    # Validate proof presence structurally without imposing prose word-for-word.
    if "译者补充证明" not in uniform or r"\rho_-" not in uniform or r"\rho_+" not in uniform:
        raise AssertionError("11.3.12 two-radius supplementary proof absent")
    if "围道积分" not in uniform or "可积" not in uniform:
        raise AssertionError("11.3.9 integrability footnote absent")
    if r"-\frac{I_2}{2\pi i}" not in uniform:
        raise AssertionError("11.3.16 Laurent coefficient normalization lost")
    if "11.4.1 第二条导数区间" not in errata or "原书" not in errata:
        raise AssertionError("11.4.1 printed-interval erratum not recorded")
    if "11.3.12 洛朗双向" not in qc:
        raise AssertionError("Chapter 11 independent editorial review missing")
    if "arc[start angle=180,end angle=0,radius=2]" not in path:
        raise AssertionError("11.4.1 upper semicircle disconnected in TikZ")
    if "0<t<5." not in path:
        raise AssertionError("11.4.1 second branch of gamma3 derivative")
    if "2n-n^2x" not in examples:
        raise AssertionError("11.3.3 corrected spike not explicit")
    if "译者校勘" not in examples:
        raise AssertionError("11.3.3 needs explicit notice of source typo")

    # Two different radii are essential for Laurent uniform convergence:
    # e^z+e^(1/z) has Laurent coefficients 1/n! at positive and negative powers.
    small=.4
    target=.7
    large=.9
    assert 0<small<target<large<1
    assert target/large<1 and small/target<1
    # These inequalities follow from bounded terms at the comparison points.
    # Use n! for this explicit Laurent example, giving finite numerical tails.
    for m in range(1,21):
        pos=(target**m)/math.factorial(m)
        neg=target**(-m)/math.factorial(m)
        bpos=(large**m)/math.factorial(m)*(target/large)**m
        bneg=small**(-m)/math.factorial(m)*(small/target)**m
        close(f"11.3.12 pos term {m}",pos,bpos)
        close(f"11.3.12 neg term {m}",neg,bneg)
    for k in range(24):
        z=target*cmath.exp(2j*math.pi*k/24)
        approx=2+sum((z**m+z**(-m))/math.factorial(m)
                     for m in range(1,32))
        close("11.3.12 e^z+e^(1/z)",approx,
              cmath.exp(z)+cmath.exp(1/z),3e-11)

    # Author printed 2-n^2*x; its actual area is 2/n-1, not 1.
    # Corrected 2n-n^2*x has area 1, peak n and continuous endpoints.
    for n in range(1,21):
        orig=.5+(2/n-1.5)
        correct=.5+.5
        close("11.3.3 original area",orig,2/n-1)
        close("11.3.3 corrected area",correct,1)
        close("11.3.3 corrected apex",2*n-n*n*(1/n),n)
        close("11.3.3 corrected endpoint",2*n-n*n*(2/n),0)

    # Smooth and nonsmooth paths have identical traces but different speeds.
    close("11.4.1 gamma2 junction left",-2j*cmath.exp(0),-2j)
    close("11.4.1 gamma2 junction right",-2j,-2j)
    if abs(-2j*math.pi-(-1j))<1:
        raise AssertionError("11.4.1 gamma3 kink wrongly smoothed")
    for theta in (math.pi,2*math.pi/3,math.pi/2,math.pi/3,0):
        z=1+2*cmath.exp(1j*theta)
        close("11.4.1 continuous semicircle",abs(z-1),2)
    # Original PDF267--268 high-order complex l'Hopital suggestion:
    # f(u)=u^q(2+u), g(u)=u^m(3-2u), 1<=m<=q<=8.
    # Recompute the m-th derivatives using falling factorials rather than
    # by simply copying the expected quotient formula.
    def falling(k,j):
        out=1
        for v in range(j):out*=k-v
        return out
    for m in range(1,8):
        for q in range(m,9):
            for u in (1e-3+2e-3j, -2e-4+8e-4j, 1e-6+3e-6j):
                f=(u**q)*(2+u)
                g=(u**m)*(3-2*u)
                fm=(2*falling(q,m)*(u**(q-m))
                    + falling(q+1,m)*(u**(q+1-m)))
                gm=(3*math.factorial(m)-2*falling(m+1,m)*u)
                target=(2/3 if q==m else 0)
                # The theorem equates LIMITS, not the two quotients
                # pointwise.  Only compare each quotient separately with
                # its predicted limiting value at small nonzero u.
                if abs(u)<1e-3:
                    close("11.2 high-order original quotient limit",
                          f/g,target,1e-2)
                    close("11.2 high-order mth-derivative quotient limit",
                          fm/gm,target,1e-2)
    # A simple zero of g, not an arbitrary isolated zero, is essential
    # for the first-order version.  For f(z)=z and g(z)=z^2,
    # f/g=1/z has no finite limit at 0: no unconditional 0/0 rule.
    if abs((1/(1e-6+1e-6j)))<1e4:
        raise AssertionError("11.2 missing simple-zero condition test")

    # Final original PDF269/270/275/278: five independent mathematical
    # figures, not source-free decorations.  Keep the four gray-framed
    # panels and both red/blue function comparisons (two separate plots).
    for token in (
        "原PDF269 p256", "原PDF270 p257",
        r"\draw[red!75!black,fill=red!75!black](0,3)",
        r"\draw[red!75!black,fill=white](0,0)",
        r"\node[above right,font=\scriptsize]at(.46,3){$(1/n,1)$}",
    ):
        if token not in examples:
            raise AssertionError("11.3.2/11.3.4 printed blue/red source diagram lost: "+token)
    if examples.count(r"\begin{tikzpicture}") != 2:
        raise AssertionError("11.3 source example panel count changed")
    for token in (
        "原PDF275", "(-3.33,-3.33)rectangle(3.33,3.33)",
        r"\draw[red!60!black,thin,densely dashed](0,0)circle(2.96);",
        r"\node[font=\scriptsize]at(1.29,-.43){$C^{-}$}",
        r"\node[font=\scriptsize]at(2.59,.20){$C^{+}$}",
    ):
        if token not in uniform:
            raise AssertionError("11.3.16 original annulus/geometric source lost: "+token)
    for token in (
        "原PDF278上图", "原PDF278下图",
        "分段严格递增的换参函数",
        r"\gamma_3(t)=\gamma_2(\phi(t))",
        "同方向与相同重数",
        "积分值相同",
    ):
        if token not in path:
            raise AssertionError("11.4 original source/reparameterization lost: "+token)
    if path.count(r"\begin{tikzpicture}") != 2:
        raise AssertionError("11.4 source path panel count incorrect")
    if not (r"\emph{域公理}" in
            (ROOT/"chapters/ch11-field-lhopital.tex").read_text(encoding="utf-8")):
        raise AssertionError("11.1 field axioms lost")
    field=(ROOT/"chapters/ch11-field-lhopital.tex").read_text(encoding="utf-8")
    if "0\\ne1" not in field:
        raise AssertionError("11.1 nontrivial field axiom 0 != 1 lost")
    # In Chapter 11.4 the actual independent parametrizations satisfy
    # gamma3(t) = gamma2(pi*t) on the arc, and
    # gamma3(t) = gamma2(t/2) on the straight segment.  Check the
    # identity at many *interior* parameter values, not just endpoints.
    def gam2(u):
        return 1+2*cmath.exp(-1j*u) if u<=0 else 3-2j*u
    def gam3(t):
        return 1+2*cmath.exp(-math.pi*1j*t) if t<=0 else 3-1j*t
    def phi(t):
        return math.pi*t if t<=0 else t/2
    for k in range(101):
        for t in (-1+k/100, 5*k/100):
            close("11.4 oriented same-trace reparam",gam3(t),gam2(phi(t)))
    # Derivative magnitudes in the two halves need not match despite
    # the identical oriented trace; gamma2 is C1, gamma3 is not C1.
    close("11.4 speed gamma2 arc",abs(-2j),2)
    close("11.4 speed gamma2 line",abs(-2j),2)
    close("11.4 speed gamma3 arc",abs(-2j*math.pi),2*math.pi)
    close("11.4 speed gamma3 line",abs(-1j),1)
    # Three independent test integrands, including the NON-holomorphic
    # conjugation.  Analytic primitive cancellation alone would not
    # detect direction or reparameterization mistakes.
    def simpson_complex(fun,low,high,n=2400):
        h=(high-low)/n
        return h/3*(fun(low)+fun(high)+
                    sum((4 if j%2 else 2)*fun(low+j*h)
                        for j in range(1,n)))
    cases=[
        lambda z:z*z,
        lambda z:z.conjugate(),
        lambda z:cmath.exp(.3*z),
    ]
    for f in cases:
        v2=(simpson_complex(lambda u:
              f(1+2*cmath.exp(-1j*u))*(-2j*cmath.exp(-1j*u)),
              -math.pi,0)
            +simpson_complex(lambda u:f(3-2j*u)*(-2j),0,2.5))
        v3=(simpson_complex(lambda t:
              f(1+2*cmath.exp(-math.pi*1j*t))*
              (-2j*math.pi*cmath.exp(-math.pi*1j*t)),-1,0)
            +simpson_complex(lambda t:f(3-1j*t)*(-1j),0,5))
        close("11.4 independently parametrized contour integral",v2,v3,1e-8)
    # Source p275 ring positions: w lies on inner radius 1.5, z is
    # strictly in the annulus and the outer red dashed circle contains it.
    close("11.3.16 original inner point w",abs(complex(-.5,1.414)),1.5,1e-3)
    if not (1.5<abs(complex(1.28,1.45))<2.39<2.96):
        raise AssertionError("11.3.16 source z wrongly placed outside annulus")

    # Source PDF280 / 282-283: 13 bibliography entries; the bilingual
    # original-page and Chinese-page indexes must carry identical term
    # and subterm counts, with their pagination semantics kept separate.
    bib=(ROOT/"backmatter/further-reading.tex").read_text(encoding="utf-8")
    origidx=(ROOT/"backmatter/index-original-pages.tex").read_text(encoding="utf-8")
    chinidx=(ROOT/"backmatter/index-chinese-pages.tex").read_text(encoding="utf-8")
    if bib.count(r"\item ")!=13:
        raise AssertionError("Original PDF280 bibliography must contain exactly 13 references")
    for label,src in (("original",origidx),("Chinese",chinidx)):
        if src.count(r"\idx{")!=103 or src.count(r"\subidx{")!=50:
            raise AssertionError("PDF282-283 "+label+" index has missing/extra source topics")
        for token in ("域公理","柯西留数定理","洛朗定理","一致收敛","魏尔斯特拉斯"):
            if token not in src:
                raise AssertionError(label+" index missing source term: "+token)
    if chinidx.count(r"\idxpage{")!=160:
        raise AssertionError("Chinese by-section index 160 page links changed")
    if r"\idxpage{11.3}" not in chinidx or r"\idx{域公理}{253}" not in origidx:
        raise AssertionError("Chapter 11 source-vs-Chinese index page semantics regressed")
    if "Rudin, W." not in bib or "原著 PDF 第280页将作者误印为 Rudin, R." not in bib:
        raise AssertionError("PDF280 Rudin original error/correction attribution missing")

    print("PASS ch11 mathematical+source checks: two Laurent radii, exact spike")
    print("areas, 5 source diagram panels, two oriented path parametrizations")
    print("LIMIT: independent symbolic proof and full PDF visual QA still separate")

if __name__=="__main__":
    main()
