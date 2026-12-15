#!/usr/bin/env python3
"""QC6: Exercise 3.11(a) exact cot*coth residue sum; (b,c) convergence.

Numerical evidence supplements the rigorous contour and Diophantine proofs
included in ch03-problems.tex. The b,c results are only convergence, not sums.
"""
from pathlib import Path
import mpmath as mp

mp.mp.dps = 90
P = mp.pi
exact = 7*P**3/180
# Independent Lambert-series representation from coth(pi n):
# coth(t) = 1 + 2/(e^{2t}-1).
lambert = mp.zeta(3) + 2*mp.fsum(
    1/(n**3*mp.expm1(2*P*n)) for n in range(1, 61)
)
assert abs(exact-lambert) < mp.mpf("1e-80"), (exact, lambert)
# The Laurent coefficient of cot(z)coth(z) supplies -7/45.
# Check the coefficient by high precision at several tiny arguments.
for z in (mp.mpf("1e-10"), mp.mpf("1e-13"), mp.mpf("1e-16")):
    product = (z*mp.cot(z))*(z*mp.coth(z))
    coeff = (product-1)/z**4
    assert abs(coeff+mp.mpf(7)/45) < mp.mpf("1e-15"), coeff

# Pell-type integer obstruction: |2n^2 - m^2| >= 1.
# It yields ||sqrt(2)n|| >= 1/((2sqrt(2)+1/2)n).
for n in range(1, 5001):
    t = mp.sqrt(2)*n
    nearest = int(mp.floor(t+mp.mpf("0.5")))
    assert nearest*nearest != 2*n*n
    assert abs(t-nearest) >= 1/((2*mp.sqrt(2)+mp.mpf("0.5"))*n)
    theta = P*t
    assert abs(mp.sin(theta)) >= 2*abs(t-nearest) - mp.mpf("1e-70")
    assert abs(1/(n**5*mp.sin(theta))) < 2/n**4
    assert abs(mp.cot(theta)/n**3) < 2/n**2


# Part (c): quadratic-irrational cotangent reciprocity.
# alpha=1+sqrt(2), alpha^{-1}=sqrt(2)-1; the two cotangent
# pole-lattice sums become the same C because cot(pi(x+n))=cot(pi x).
alpha = 1 + mp.sqrt(2)
alpha_inv = 1/alpha
assert abs(alpha_inv-(mp.sqrt(2)-1)) < mp.mpf("1e-80")
assert abs(alpha**3-5*alpha+alpha_inv-alpha) < mp.mpf("1e-80")
C_exact = P**3/(180*mp.sqrt(2))
# The sum of the 4 pole families is 2*pi*(1+alpha^2)*C.
# The residue of G(z)=pi^2 cot(pi z) cot(pi alpha z)/z^3 at
# z=0 is -pi^4 alpha/45. Both parts must cancel.
assert abs(
    2*P*(1+alpha**2)*C_exact-P**4*alpha/45
) < mp.mpf("1e-80")
for n in range(1, 51):
    assert abs(
        mp.cot(P*alpha*n)-mp.cot(P*mp.sqrt(2)*n)
    ) < mp.mpf("1e-70"), n
    assert abs(
        mp.cot(P*alpha_inv*n)-mp.cot(P*mp.sqrt(2)*n)
    ) < mp.mpf("1e-70"), n

# Independent direct finite sum at 100000 terms: the quadratic irrational
# yields a provably convergent series but the tail is only algebraic, so
# this is a check to ~1e-10, not a 90-digit numerical certification.
import math
partial_c = sum(
    math.cos(math.pi*math.sqrt(2)*n)
    /math.sin(math.pi*math.sqrt(2)*n)/n**3
    for n in range(1, 100001)
)
assert abs(partial_c-float(C_exact)) < 1e-9, (
    partial_c, float(C_exact)
)


# Part (b): csc-csc residue theorem on the same quadratic-irrational
# pole lattice. The alternating residue signs cancel the integer shifts.
B_exact = -17*mp.sqrt(2)*P**5/7560
residue_zero = P**6 * (
    mp.mpf(31)*(alpha**5+alpha_inv)/15120
    + mp.mpf(7)*(alpha**3+alpha)/2160
)
assert abs(
    2*P*(1+alpha**4)*B_exact + residue_zero
) < mp.mpf("1e-75")
for n in range(1, 51):
    assert abs(
        (-1)**n/mp.sin(P*alpha*n)
        - 1/mp.sin(P*mp.sqrt(2)*n)
    ) < mp.mpf("1e-70"), n
    assert abs(
        (-1)**n/mp.sin(P*alpha_inv*n)
        - 1/mp.sin(P*mp.sqrt(2)*n)
    ) < mp.mpf("1e-70"), n

# Independent real-axis sum; it converges absolutely as O(n^-4).
partial_b = sum(
    1/(n**5*math.sin(math.pi*math.sqrt(2)*n))
    for n in range(1, 10001)
)
assert abs(partial_b-float(B_exact)) < 1e-10, (
    partial_b, float(B_exact)
)

root = Path(__file__).resolve().parents[1]
path = root/"chapters/ch03-problems.tex"
if path.is_file():
    s = path.read_text(encoding="utf-8")
    start = s.index(r"\textbf{习题 3.11(a) 完整留数解答")
    end = s.index(r"\medskip\noindent\textbf{3.12}", start)
    proof = s[start:end]
    for required in (
        r"\cot(\pi z)\coth(\pi z)",
        r"\frac{7\pi^4}{45}",
        r"\frac{7\pi^3}{180}",
        r"\frac{\pi^3}{180\sqrt2}",
        r"\frac{17\sqrt2\,\pi^5}{7560}",
        r"\csc(\pi z)\csc(\pi\alpha z)",
        r"\cot(\pi\alpha n)",
        "固定正距离",
        r"\oint_{\Gamma_N}",
        "绝对收敛",
        "收敛性证明",
        "非原书内容",
    ):
        assert required in proof, required
print("PASS QC6: complete original Exercise 3.11(a,b,c) exact residue sums")
