#!/usr/bin/env python3
"""QC6 independent audit of Chapter 3 Exercise 3.10 (a)-(d).

Checks four beta/digamma closed forms, convergence, multiplication and
reflection identities, and independently integrated singular endpoints.
"""
from pathlib import Path
import mpmath as mp

mp.mp.dps = 90
P, G = mp.pi, mp.euler
expected = (
    -P**2 / 3 - mp.sqrt(3)*P*mp.log(3),
     P**2 / 3 - mp.sqrt(3)*P*mp.log(3),
    -P**2 / mp.sqrt(2) - 3*mp.sqrt(2)*P*mp.log(2),
     P**2 / mp.sqrt(2) - 3*mp.sqrt(2)*P*mp.log(2),
)
a_values = (mp.mpf(1)/3, mp.mpf(2)/3, mp.mpf(1)/4, mp.mpf(3)/4)
assert abs(mp.digamma(mp.mpf(1)/3) + mp.digamma(mp.mpf(2)/3) + 2*G + 3*mp.log(3)) < mp.mpf("1e-80")
assert abs(mp.digamma(mp.mpf(2)/3) - mp.digamma(mp.mpf(1)/3) - P/mp.sqrt(3)) < mp.mpf("1e-80")
assert abs(mp.digamma(mp.mpf(1)/4) + mp.digamma(mp.mpf(3)/4) + 2*G + 6*mp.log(2)) < mp.mpf("1e-80")
assert abs(mp.digamma(mp.mpf(3)/4) - mp.digamma(mp.mpf(1)/4) - P) < mp.mpf("1e-80")
for idx, (a, expected_value) in enumerate(zip(a_values, expected), 1):
    b = 1-a
    assert a > 0 and b > 0
    beta_diff = mp.beta(a,b)*(mp.digamma(a)-mp.digamma(a+b))
    assert abs(beta_diff-expected_value) < mp.mpf("1e-80"), idx
    direct = mp.quad(
        lambda x: x**(a-1)*(1-x)**(b-1)*mp.log(x),
        [0, mp.mpf("0.01"), mp.mpf("0.1"), mp.mpf("0.5"), mp.mpf("0.9"), 1],
    )
    assert abs(direct-expected_value) < mp.mpf("1e-17"), (
        idx, mp.nstr(direct-expected_value, 20)
    )
assert abs(expected[1]-expected[0] - 2*P**2/3) < mp.mpf("1e-80")
assert abs(expected[3]-expected[2] - mp.sqrt(2)*P**2) < mp.mpf("1e-80")

root = Path(__file__).resolve().parents[1]
source_path = root / "chapters/ch03-problems.tex"
if source_path.exists():
    source = source_path.read_text(encoding="utf-8")
    start = source.index(r"\textbf{习题 3.10 补充完整解答")
    end = source.index(r"\medskip\noindent\textbf{3.11}", start)
    proof = source[start:end]
    for required in (
        r"\psi(a)-\psi(a+b)",
        r"\psi(2/3)-\psi(1/3)",
        r"\psi(3/4)-\psi(1/4)",
        r"\frac{\pi^2}{3}",
        r"\frac{\pi^2}{\sqrt2}",
        r"\sqrt3\,\pi\log3",
        r"3\sqrt2\,\pi\log2",
        "可积支配", "非原书内容",
    ):
        assert required in proof, required
print("PASS QC6 exercise 3.10: four exact beta-log integrals and 90-digit checks")
