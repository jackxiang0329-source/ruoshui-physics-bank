#!/usr/bin/env python3
"""QC6: exact recurrence for Exercise 3.1(a), and P3/P4/P5 in 3.1(b).

All coefficients are rational in two formal variables:
ell = log(z_j), t = 2*pi*i. No floating-point approximations.
An independently generated Bernoulli-polynomial expression checks m=0..5.
"""
from fractions import Fraction
from math import comb
from pathlib import Path


def source_recurrence(max_m: int = 5) -> list[dict[tuple[int, int], Fraction]]:
    # Q_m(ell)=ell*P_m(ell); key (a,b) represents ell**a * t**b.
    Q = [{(1, 0): Fraction(1)}]
    for m in range(1, max_m+1):
        result = {(m+1, 0): Fraction(1)}
        for k in range(m):
            factor = Fraction(comb(m+1, k), k+1)
            for (a, b), coeff in Q[k].items():
                key = (a, b+m-k)
                result[key] = result.get(key, Fraction(0))-factor*coeff
        Q.append({key: val for key, val in result.items() if val})
    return Q


Q = source_recurrence()
P = [{(a-1, b): value for (a, b), value in q.items()} for q in Q]
expect = [
    {(0, 0): Fraction(1)},
    {(1, 0): Fraction(1), (0, 1): Fraction(-1)},
    {(2, 0): Fraction(1), (1, 1): Fraction(-3, 2), (0, 2): Fraction(1, 2)},
    {(3, 0): Fraction(1), (2, 1): Fraction(-2), (1, 2): Fraction(1)},
    {(4, 0): Fraction(1), (3, 1): Fraction(-5, 2),
     (2, 2): Fraction(5, 3), (0, 4): Fraction(-1, 6)},
    {(5, 0): Fraction(1), (4, 1): Fraction(-3),
     (3, 2): Fraction(5, 2), (1, 4): Fraction(-1, 2)},
]
assert P == expect, (P, expect)

# Independent derivation: t^n B_n(ell/t) with its constant term deleted.
# B_n(u)=sum_{k=0}^n binomial(n,k)*B_k*u**(n-k).
B = [Fraction(1)]
for n in range(1, 7):
    B.append(
        -sum(Fraction(comb(n+1, k))*B[k] for k in range(n))
        / Fraction(n+1)
    )
assert B == [
    Fraction(1), Fraction(-1, 2), Fraction(1, 6),
    Fraction(0), Fraction(-1, 30), Fraction(0), Fraction(1, 42),
]
for m in range(6):
    independent = {
        (m+1-k, k): Fraction(comb(m+1, k))*B[k]
        for k in range(m+1) if B[k]
    }
    assert Q[m] == independent, (m, Q[m], independent)

# Nontrivial independent numerical verification: f(x)=1/(1+x^3).
# Compute every I_m (m=0..5) three ways:
#   (1) residue formula using the formal Q_m coefficients above,
#   (2) Mellin derivative pi/3*csc(pi*(1+s)/3),
#   (3) direct real-axis log-moment quadrature.
import mpmath as mp

mp.mp.dps = 65
pi = mp.pi
roots = [mp.exp(1j*pi/3), mp.exp(1j*pi), mp.exp(5j*pi/3)]
logs = [1j*pi/3, 1j*pi, 5j*pi/3]
t = 2j*pi
for m in range(6):
    residue_sum = mp.fsum(
        1/(3*z*z) * mp.fsum(
            mp.mpf(c.numerator)/c.denominator * ell**a * t**b
            for (a, b), c in Q[m].items()
        ) for z, ell in zip(roots, logs)
    )
    from_residues = -residue_sum/(m+1)
    from_mellin = mp.diff(
        lambda s: pi/3*mp.csc(pi*(s+1)/3), 0, m
    )
    direct = mp.quad(
        lambda x: mp.log(x)**m/(1+x**3),
        [0, 1, 3, 20, mp.inf],
    )
    assert abs(from_residues-from_mellin) < mp.mpf("1e-55"), m
    assert abs(from_residues-direct) < mp.mpf("1e-55"), m

# Verify polynomial coefficients remain protected in the actual TeX chapter.
root = Path(__file__).resolve().parents[1]
chapter = root/"chapters/ch03-problems.tex"
if chapter.is_file():
    text = chapter.read_text(encoding="utf-8")
    start = text.index(r"\textbf{习题 3.1(a)、(b) 递推及通用多项式完整证明")
    end = text.index(r"\textbf{习题 3.1(c) 双重严格解法", start)
    proof = text[start:end]
    for item in (
        r"Q_m(\ell)",
        r"\binom{m+1}{k}",
        r"\mathcal P_3(\ell)",
        r"\mathcal P_4(\ell)",
        r"\mathcal P_5(\ell)",
        r"\frac{20\pi^2}{3}",
        r"\frac{8\pi^4}{3}",
        "非原书内容",
        "留数定理",
    ):
        assert item in proof, item

print("PASS QC6: Exercise 3.1(a,b) exact rational recurrence and independent Bernoulli m=0..5")
