#!/usr/bin/env python3
"""QC6: rigorous (5.125) absolute-error propagation from Poisson remainder.

Independent high-precision checks for five real (x,y) pairs, including y<0.
The bound concerns the INFINITE n-series, not its additional numerical tail.
"""
from pathlib import Path
import mpmath as mp

mp.mp.dps = 70
q = mp.exp(-4 * mp.pi**2)  # a=1/2 in (5.121)
E = 2*q/(1-q**3)
assert E < mp.mpf("1.432e-17")

cases = (
    ("0.7", "0.9"),
    ("1", "1"),
    ("2", "3"),
    ("0.4", "-1.25"),
    ("-1.1", "2.4"),
)
for xx, yy in cases:
    x, y = mp.mpf(xx), mp.mpf(yy)
    series = mp.mpc(0)
    for n in range(1, 160):
        f = (2*x*(1-mp.cos(2*x*y)*mp.cosh(n*y))
             + n*mp.sin(2*x*y)*mp.sinh(n*y))
        g = (2*x*mp.sin(2*x*y)*mp.cosh(n*y)
             + n*mp.cos(2*x*y)*mp.sinh(n*y))
        series += mp.exp(-mp.mpf(n)**2/4)/(n*n+4*x*x)*(f+1j*g)
    approx = (
        mp.erf(x)
        + mp.exp(-x*x)/(2*mp.pi*x)*
          (1-mp.cos(2*x*y)+1j*mp.sin(2*x*y))
        + 2*mp.exp(-x*x)/mp.pi*series
    )
    actual_error = abs(mp.erf(x+1j*y)-approx)
    rigorous_bound = (
        2/mp.sqrt(mp.pi)*mp.exp(-x*x)*E*
        mp.quad(lambda u: mp.exp(u*u), [0, abs(y)])
    )
    elementary_bound = (
        2/mp.sqrt(mp.pi)*mp.exp(-x*x)*E*abs(y)*mp.exp(y*y)
    )
    # n>=160 series truncation is negligible (<1e-1000 for these pairs).
    assert actual_error < rigorous_bound < elementary_bound, (
        x, y, actual_error, rigorous_bound)
    print("case", xx, yy,
          "actual", mp.nstr(actual_error, 12),
          "upper", mp.nstr(rigorous_bound, 12))


# The *finite-N* series has an additional, independently bounded tail.
# Use both a nontrivial truncation (N=12) and more converged sums (N=20).
for N in (12, 16, 20):
    for xx, yy in (("0.7","0.9"), ("2","3"), ("-1.1","2.4")):
        x, y = mp.mpf(xx), mp.mpf(yy)
        n0 = N + 1
        rho = mp.exp(abs(y)-(2*n0+1)/4)
        assert 0 < rho < 1
        tail_upper = mp.exp(
            -x*x-n0*n0/4+n0*abs(y)
        )/(mp.pi*n0*(1-rho))
        poisson_upper = (
            2/mp.sqrt(mp.pi)*mp.exp(-x*x)*E*
            mp.quad(lambda u: mp.exp(u*u), [0, abs(y)])
        )
        partial = mp.mpc(0)
        for n in range(1, N + 1):
            f = (2*x*(1-mp.cos(2*x*y)*mp.cosh(n*y))
                 + n*mp.sin(2*x*y)*mp.sinh(n*y))
            g = (2*x*mp.sin(2*x*y)*mp.cosh(n*y)
                 + n*mp.cos(2*x*y)*mp.sinh(n*y))
            partial += mp.exp(-mp.mpf(n)**2/4)/(n*n+4*x*x)*(f+1j*g)
        approx_n = (
            mp.erf(x)
            + mp.exp(-x*x)/(2*mp.pi*x)
              *(1-mp.cos(2*x*y)+1j*mp.sin(2*x*y))
            + 2*mp.exp(-x*x)/mp.pi*partial
        )
        error = abs(mp.erf(x+1j*y)-approx_n)
        assert error < poisson_upper + tail_upper, (
            N, x, y, error, poisson_upper, tail_upper
        )

# Concrete counterexample to the original blanket 5e-17 absolute-error
# claim. At x=0 use the continuous limit of (5.125), not 0/0.
y = mp.mpf(3)
N = 30
approx_axis = 1j/mp.pi * (
    y + 2*mp.fsum(
        mp.exp(-mp.mpf(n)**2/4)*mp.sinh(n*y)/n
        for n in range(1, N + 1)
    )
)
observed_error = abs(mp.erf(3j)-approx_axis)
first_tail_n = N + 1
rho = mp.exp(y-(2*first_tail_n+1)/4)
tail_upper = mp.exp(
    -first_tail_n**2/4+first_tail_n*y
)/(mp.pi*first_tail_n*(1-rho))
assert tail_upper < mp.mpf("1.16e-66")
assert observed_error-tail_upper > mp.mpf("5e-17")
assert abs(observed_error-mp.mpf("3.9577450810861160886e-15")) < mp.mpf("1e-30")
print("z=3i:", mp.nstr(observed_error, 24),
      "tail<", mp.nstr(tail_upper, 7),
      "refutes source's old uniform 5e-17 bound")

root = Path(__file__).resolve().parents[1]
source = root/"chapters/ch05-05-complex-erf-laplace-intro.tex"
if source.is_file():
    doc = source.read_text(encoding="utf-8")
    for required in (
        r"\tag{5.125}", r"E_{1/2}",
        r"\frac{2e^{-4\pi^2}}{1-e^{-12\pi^2}}",
        r"\int_0^{|y|}e^{u^2}",
        r"T_N(x,y)", r"2N+3",
        r"3.9577450810861",
        "实际计算若把",
    ):
        assert required in doc, required
print("PASS QC6: exact Poisson bound (5 cases), finite-N bound (9 cases), 70 digits")
