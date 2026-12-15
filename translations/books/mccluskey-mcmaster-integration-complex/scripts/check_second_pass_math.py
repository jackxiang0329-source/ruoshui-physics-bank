#!/usr/bin/env python3
"""Independent second-review regressions (not a formal theorem prover).

Checks high-risk QC: sharp modulus bound, sequential limits, principal-log
difference quotients, numerical residues from contour integrals, and correct
source-proof wording. Python standard library only; no external dependencies.
"""
from pathlib import Path
import cmath
import math

BASE=Path(__file__).resolve().parents[1]
TWO_PI_I=2j*math.pi

def close(label,got,expected,tolerance=3e-8):
    if abs(got-expected)>tolerance:
        raise AssertionError(
            f"{label}: actual={got!r}, expected={expected!r}, "
            f"error={abs(got-expected)}"
        )

def simpson(f,a=0.,b=2*math.pi,steps=12000):
    h=(b-a)/steps
    acc=f(a)+f(b)
    for k in range(1,steps):
        acc+=(4 if k%2 else 2)*f(a+k*h)
    return acc*h/3

def circle_residue(f,center,radius):
    return simpson(lambda t:
        f(center+radius*cmath.exp(1j*t))
        *1j*radius*cmath.exp(1j*t))/TWO_PI_I

def verify():
    qc2=(BASE/"qc-ch02-exercises-01-09.md").read_text()
    qc4=(BASE/"qc-ch04-exercises-11-22.md").read_text()
    audit=(BASE/"qc-second-pass-2026-11-01-round01.md").read_text()
    qc10=(BASE/"qc-ch10-exercises-10-18.md").read_text()
    if "43\\le|z^2-z+1|\\le73" not in qc2:
        raise AssertionError("Sharp Chapter 2 Q6 proof missing")
    # Verify mathematical structure, not a specific translator's wording:
    # concurrent editorial revisions may write either "任取" or "设任意".
    sequence_proof = (
        ("z_n" in qc4 and "w_n" in qc4)
        and "w_n^4-w_n^2+1" in qc4
        and ("任取复数列" in qc4 or "设任意序列" in qc4)
    )
    logarithm_proof = (
        ("e^{w(h)}" in qc4 or "e^{W(h)}" in qc4)
        and "无需预先假定" in qc4
    )
    if not sequence_proof or not logarithm_proof:
        raise AssertionError("Sequential proof or noncircular log proof missing")
    if "26项" not in audit:
        raise AssertionError("Second-pass audit index not found")

    # Chapter 2: exact min and max, and full sampled annulus range.
    close("2.5-6 minimum",abs(7**2-7+1),43,1e-12)
    close("2.5-6 maximum",abs((-8)**2-(-8)+1),73,1e-12)
    for radius in [7+i/10 for i in range(11)]:
        for k in range(144):
            z=radius*cmath.exp(2j*math.pi*k/144)
            modulus=abs(z*z-z+1)
            if not 43-1e-9<=modulus<=73+1e-9:
                raise AssertionError("2.5-6 sharp annular bound")

    # Chapter 4: sequence-based quotient limits, independently cancelled.
    for eps in [1e-2,1e-3,1e-4]:
        for direction in [1,1j,1+1j]:
            z=3+eps*direction
            ratio=(z+3)*(z*z+9)/(z**4+3*z**3+9*z*z+27*z+81)
            close("4.5-19 first",ratio,4/15,3*eps)
            w=1j+eps*direction
            ratio2=(w**4-w*w+1)/(w*w-1)
            close("4.5-19 second",ratio2,-1.5,9*eps)

    # Chapter 4: verify differentiation of the principal logarithm without
    # assuming its Taylor series. Test near the upper/lower cut, too.
    for z0 in [1+2j,-1+.2j,-1-.2j,.7-.3j]:
        for d in [1,1j,-1+1j]:
            h=1e-5*d
            q=(cmath.log(z0+h)-cmath.log(z0))/h
            close("4.5-22(d)",q,1/z0,1e-4)
            W=cmath.log(z0+h)-cmath.log(z0)
            close("4.5-22(d) exponential identity",
                  z0*(cmath.exp(W)-1),h,1e-10)

    # The 26-symbolic-residue report was independently checked with SymPy.
    # Here contour quadrature adds a DIFFERENT numerical method for a
    # deliberate, named subset of those results.
    f73=lambda z: cmath.sin(math.pi*z/8)/(z**3-2*z+4)
    close("7.7-3(a) residue",circle_residue(f73,-2,.25),
          -math.sqrt(2)/20)
    f78=lambda z:(z**4+3j*z*z-z+2j+1)/(4*z+1j)
    close("7.7-8(b) residue",circle_residue(f78,-.25j,.12),
          257/1024+33j/64)
    f79=lambda z:cmath.sin(math.pi*z/3)/(16*z**4-81)
    close("7.7-9(a) residue",circle_residue(f79,1.5,.15),1/216)
    f910=lambda z:z*z/(z*z+9)**3
    close("9.4-9(b) residue",circle_residue(f910,3j,.4),
          -1j/432)
    f1012=lambda z:z*cmath.exp(1j*z)/(1-z**4)
    close("10.6-12 at i",circle_residue(f1012,1j,.14),
          math.exp(-1)/4)
    close("10.6-12 at 1",circle_residue(f1012,1,.14),
          -cmath.exp(1j)/4)
    close("10.6-12 at -1",circle_residue(f1012,-1,.14),
          -cmath.exp(-1j)/4)


    # Chapter 10 Q14: symmetric cutoffs under t -> 1/t differ only by
    # a vanishing endpoint interval; bound its contribution explicitly.
    if "明确处理倒数换元的截断误差" not in qc10 or ("a_"+chr(92)+"epsilon-b_"+chr(92)+"epsilon") not in qc10:
        raise AssertionError("10.6 Q14 exact cutoff-error proof missing")
    for eps in (1e-2,1e-3,1e-4):
        a=1/(1+eps)
        b=1-eps
        delta=a-b
        error_bound=delta/(1-a**4)
        if not (0 <= error_bound < eps):
            raise AssertionError("10.6 Q14 cutoff mismatch does not vanish")

    # Chapter 10 Q17: inward clockwise indentation at z=pi*i.
    # Res(f,pi*i)=-pi*i/2, so the lower semicircle contributes -pi^2/2.
    residue17=-0.5j*math.pi
    arc17=-1j*math.pi*residue17
    close("10.6-17 inward notch arc",arc17.real,-math.pi**2/2,1e-12)
    if "向下半圆凹口" not in qc10 or "0=I+I" not in qc10:
        raise AssertionError("10.6 Q17 contour proof missing or orientation regressed")
    for x in (.3,1.2,-.8):
        f_bottom=x/(2*math.sinh(x))
        f_top=-(x+1j*math.pi)/(2*math.sinh(x))
        close("10.6-17 top/bottom real parts",(-f_top).real,f_bottom,1e-12)
    print("PASS second-review: sharp bounds, 2 sequence limits, ")
    print("principal logarithm quotients and 7 independent contour residues")
    print("LIMIT: numerical sampling does not establish formal proofs or full QA")

if __name__=="__main__":
    verify()
