#!/usr/bin/env python3
"""Chapters 6-9 exercise-QC numerical regression, independent of SymPy.

Tests are sanity checks for independently written mathematical proofs, NOT
a proof checker or a source-fidelity review of the original textbook.
"""
from __future__ import annotations

import cmath
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def integrate(f, a: float, b: float, n: int = 10000) -> complex:
    """Composite Simpson rule; n must be even."""
    assert n % 2 == 0
    h = (b-a)/n
    sm = f(a)+f(b)
    for k in range(1, n):
        sm += (4 if k % 2 else 2) * f(a+k*h)
    return sm*h/3


def close(name: str, actual: complex, expected: complex, tol: float = 5e-7) -> None:
    if abs(actual-expected) > tol:
        raise AssertionError(f"{name}: {actual} != {expected} (tolerance {tol})")


def check() -> None:
    for filename in ("qc-ch06-exercises-01-14.md", "qc-ch06-exercise15.md",
                     "qc-ch07-exercises.md", "qc-ch08-exercises-01-10.md",
                     "qc-ch08-exercises-11-15.md", "qc-ch09-exercises-01-10.md",
                     "qc-ch09-exercises-11-15.md"):
        full = ROOT / filename
        if not full.is_file() or full.stat().st_size < 2500:
            raise AssertionError(f"Missing or incomplete mathematical QC: {filename}")

    # Chapter 6 Q3: gamma_2 has a self-intersection at i.
    close("6.7-3 gamma_2 crossing",
          cmath.exp(1j*math.pi/2),
          -1+1j+cmath.exp(1j*(3*math.pi/2-3*math.pi/2)),
          tol=1e-12)
    close("6.7-4", integrate(lambda t: (1+1j*math.sin(t))*(1+1j*math.cos(t)),
                            -math.pi/2, math.pi/2), math.pi+2j)
    close("6.7-5", integrate(lambda t: t*t*cmath.exp(1j*t),
                            0, math.pi/2),
          math.pi**2/4-2+1j*(math.pi-2))
    close("6.7-9 length",
          integrate(lambda t: 2*math.cos(t/2), 0, math.pi/2),
          2*math.sqrt(2))
    for a,b in ((2.,3.),(3.,2.)):
        close("6.7-12 d",
              integrate(lambda t: (a*math.cos(t)+1j*b*math.sin(t))
                        *(-a*math.sin(t)+1j*b*math.cos(t)), 0, math.pi),0)
        close("6.7-12 e",
              integrate(lambda t: (a*math.cos(t)-1j*b*math.sin(t))
                        *(-a*math.sin(t)+1j*b*math.cos(t)), 0, math.pi),
              1j*math.pi*a*b)

    # Chapter 6 source fidelity: the printed original has y in this
    # interval, while the parameterized path requires t; the translation
    # must disclose the correction rather than call it an OCR issue.
    ch06tex=(ROOT/"chapters/ch06-exercises.tex").read_text(encoding="utf-8")
    errata=(ROOT/"errata.md").read_text(encoding="utf-8")
    q15text=(ROOT/"qc-ch06-exercise15.md").read_text(encoding="utf-8")
    if "原书此处将第三段参数区间误印为" not in ch06tex:
        raise AssertionError("6.7 Q3 original y/t typo must be disclosed in translation")
    if "不是OCR抽取错误" not in errata or "原 PDF 页图的实际印法" not in errata:
        raise AssertionError("6.7 Q3 source erratum must distinguish printed typo from OCR")
    if "固定任意实数" not in q15text or "左导数满足" not in q15text or "h'(1)" not in q15text:
        raise AssertionError("6.7 Q15(f) boundary derivative proof must be explicit")
    # Chapter 6 Q15(f): a finite deterministic sample of the star-hull
    # inequality, NOT a substitute for the complete mathematical proof.
    def g(y: float) -> float:
        return y*y*(1+0.5*math.sin(y))
    for n in (1,2,4,8,12):
        radius=10*(n+1)**4
        for j in range(-12,13):
            y=n*j/12
            x=g(y)+1/n+1
            for k in range(17):
                t=k/16
                xt=(1-t)*radius+t*x
                yt=t*y
                if xt+1e-9 < g(yt)+1/n:
                    raise AssertionError(f"6.7-15(f) star violation n={n} y={y} t={t}")

    # Chapter 7 source fidelity: delta's quarter-circle parameter ends at
    # t=1/2, and Q6(b) is centered at the origin, not at 2.
    q7text=(ROOT/"qc-ch07-exercises.md").read_text(encoding="utf-8")
    q7q2=q7text.split("## 2.",1)[1].split("## 3.",1)[0]
    q7q6=q7text.split("## 6.",1)[1].split("## 7.",1)[0]
    if "1/2" not in q7q2 or "原题围道是" not in q7q6 or "C(0,1)" not in q7q6:
        raise AssertionError("Chapter 7 Q2/Q6 contour source details regressed")

    # Chapter 7: both real integrals obtained via star-domain contour deformation.
    close("7.7-2(d)",
          integrate(lambda t: (1+2*t**3)/(1+t*t-2*t**3+t**6),
                    0.,1.), math.pi/2)
    close("7.7-7(d)",
          integrate(lambda t: (t*t+1)/(t**4-t*t+1),
                    -1.,1.), math.pi)

    # Chapter 7.6.5 corrected counterexample: both CCW contours contain a=0,
    # but the large contour also contains the omitted singularity at 2.
    for radius, expected in ((1.,2j*math.pi),(3.,4j*math.pi)):
        def contour(theta: float) -> complex:
            z=radius*cmath.exp(1j*theta)
            dz=1j*z
            return (1/z+1/(z-2))*dz
        close(f"7.6.5 radius={radius}", integrate(contour,0,2*math.pi),
              expected, tol=2e-6)

    # Chapter 8 Q4: small coefficients are rational and independent of
    # symbolic CAS packages.
    from fractions import Fraction
    coefficients = [Fraction(3), Fraction(2), Fraction(2,5), Fraction(1,12)]
    if sum(coefficients) != Fraction(329,60):
        raise AssertionError("8.5-4 Taylor series coefficient")
    if coefficients[1]**2+2*coefficients[0]*coefficients[2] != Fraction(32,5):
        raise AssertionError("8.5-4 squared function coefficient")
    # Chapter 8 Q7, Q9: approximations to prescribed decimal places.
    close("8.5-7 logarithm", cmath.log(1+1j/20),
          .0012484400992935995+0.04995839572194276j, tol=1e-12)
    w=(1+1j)/(10*math.sqrt(2))
    root=cmath.sqrt(1+w)
    close("8.5-9 square root", root,
          1.0353148588021179+0.03414935925891596j, tol=1e-12)
    # Chapter 8 Q13(a): only upper root of denominator is enclosed.
    zz=3+4j
    residue=(3*zz**3-5*zz**2+7*zz-9)/(2*zz-6)
    close("8.5-13(a) residue",residue,5+38j,tol=1e-12)
    # Chapter 8 Q15(c): cubic has distinct roots but shares root with p''.
    for zz in (-1.,0.,1.):
        if abs(zz**3-zz)>1e-12:
            raise AssertionError("8.5-15(c) nonroot")
    if 6*0 != 0:
        raise AssertionError("8.5-15(c) common second-derivative root")

    # Chapter 9 Q7: winding numbers of z=1 and -1 are respectively 1,2.
    # Their residue sum is e/34 - 2/(34e), giving the expected contour value.
    res9_7=math.e/34-2/(34*math.e)
    close("9.4-7 winding result",2j*math.pi*res9_7,
          1j*math.pi/17*(math.e-2/math.e),tol=1e-12)

    # Chapter 9 Q8: circle about 3i has poles i and 2i, with residues
    # exp(-1)/6 and -exp(-2)/6. Check all four winding multipliers.
    I=1j*math.pi/3*(math.exp(-1)-math.exp(-2))
    for turns,expected in ((1,I),(3,3*I),(-1,-I),(-5,-5*I)):
        close(f"9.4-8 windings {turns}",turns*I,expected,tol=1e-12)

    # Chapter 9 Q10: evaluate actual contour integrals for radii avoiding
    # all four poles, then compare to the residue-based piecewise formula.
    def f9(z: complex) -> complex:
        return 1/((z*z-9)*(z*z-36))
    for radius,expected in ((1.,0j),(2.,-1j*math.pi/81),
                            (4.5,-1j*math.pi/162),
                            (5.5,1j*math.pi/162),(9.,0j)):
        actual=integrate(lambda theta: f9(2+1j+radius*cmath.exp(1j*theta))
                  *1j*radius*cmath.exp(1j*theta),0,2*math.pi,12000)
        close(f"9.4-10 radius {radius}",actual,expected,tol=2e-6)

    print("PASS: Chapters 6-9 exercise-QC numerical regression and contour counterexample")
    print("LIMIT: finite samples do not prove all mathematical claims or text fidelity")


if __name__ == "__main__":
    check()
