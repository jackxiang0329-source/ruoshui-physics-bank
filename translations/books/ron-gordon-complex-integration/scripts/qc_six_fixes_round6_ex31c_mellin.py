#!/usr/bin/env python3
"""QC6 original Exercise 3.1(c): two exact log-moment integrals, endpoints.

Independent Mellin-derivative and Fourier/polylog approaches are checked
against direct high precision quadrature for all parameter regimes.
"""
from pathlib import Path
import mpmath as mp

mp.mp.dps = 75
P = mp.pi


def answer(beta: mp.mpf, power: int) -> mp.mpf:
    if abs(beta) == 1:
        return 2*P**2/3 if power == 2 else 8*P**4/15
    if beta == 0:
        return P**2/3 if power == 2 else 7*P**4/15
    if power == 2:
        return P**3*beta*(1-beta**2)/(3*mp.sin(P*beta))
    if power == 4:
        return P**5*beta*(1-beta**2)*(7-3*beta**2)/(15*mp.sin(P*beta))
    raise ValueError(power)


for label in ("0", "0.25", "-0.7", "0.8", "0.99", "1", "-1"):
    beta = mp.mpf(label)
    theta = P*beta
    for p in (2, 4):
        def density(x):
            if abs(beta) == 1:
                # At x=1 the original quotient is removable. Use a
                # numerically stable version for these endpoint cases.
                ratio = mp.log(x)/(x-1) if x != 1 else mp.mpf(1)
                return ratio**2*(mp.log(x)**(p-2) if p > 2 else 1)
            return mp.log(x)**p/(x*x+2*x*mp.cos(theta)+1)

        quadrature = mp.quad(
            density, [0, mp.mpf("0.01"), mp.mpf("0.25"),
                      mp.mpf("0.8"), 1, mp.mpf("1.2"), 2, 10, mp.inf]
        )
        expected = answer(beta, p)
        assert abs(quadrature-expected) < mp.mpf("1e-60"), (
            label, p, mp.nstr(quadrature-expected, 25)
        )
        if abs(beta) not in (0, 1) and p == 2:
            # Independent trigonometric Fourier/polylog sum.
            fourier = -4*mp.im(
                mp.polylog(3, -mp.exp(1j*theta))
            )/mp.sin(theta)
            assert abs(fourier-expected) < mp.mpf("1e-60"), (
                label, fourier-expected
            )
        print("beta", label, "log-power", p,
              "value", mp.nstr(expected, 18),
              "error", mp.nstr(quadrature-expected, 6))

# Coefficient extraction from the Mellin transform.
for beta in map(mp.mpf, ("0", "0.4", "-0.7")):
    theta = P*beta
    def mellin_u(u):
        if beta == 0:
            return P*u/mp.sin(P*u) if u else mp.mpf(1)
        return P*mp.sin(u*theta)/(mp.sin(P*u)*mp.sin(theta)) if u else theta/mp.sin(theta)
    for p in (2, 4):
        value = mp.diff(mellin_u, 0, p)
        assert abs(value-answer(beta, p)) < mp.mpf("1e-55"), (
            beta,p,value-answer(beta,p)
        )

root = Path(__file__).resolve().parents[1]
source_path = root / "chapters/ch03-problems.tex"
if source_path.exists():
    src = source_path.read_text(encoding="utf-8")
    start = src.index(r"\textbf{习题 3.1(c) 双重严格解法")
    end = src.index(r"\noindent\textbf{3.2}", start)
    proof = src[start:end]
    for required in (
        r"\frac{\pi^3\beta(1-\beta^2)}",
        r"\frac{\pi^5\beta(1-\beta^2)(7-3\beta^2)}",
        r"\sum_{k=1}^{\infty}",
        r"M(1+u;\theta)",
        "独立检验",
        r"\pm1",
        "非原书内容",
    ):
        assert required in proof, required
print("PASS QC6: original 3.1(c) two log moments, endpoints and Fourier check")
