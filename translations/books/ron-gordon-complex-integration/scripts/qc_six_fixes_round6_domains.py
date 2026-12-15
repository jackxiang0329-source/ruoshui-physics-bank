#!/usr/bin/env python3
"""QC6: actual convergence, log-product and dilogarithm branch conditions.

High-precision test samples back up the proofs in the numbered formulas.
Original defects are preserved as described in the text, not as false equalities.
"""
from pathlib import Path

import mpmath as mp

mp.mp.dps = 65
checks = 0
N = 500
for r, theta in (("0.38", "0.7"), ("-0.63", "2.1"), ("0", "1.8")):
    r, theta = mp.mpf(r), mp.mpf(theta)
    z = r * mp.exp(1j*theta)
    s = mp.fsum(z**k for k in range(N))
    assert abs(s - 1/(1-z)) < mp.mpf("1e-55")
    cosine = mp.fsum(r**k*mp.cos(k*theta) for k in range(N))
    sine = mp.fsum(r**k*mp.sin(k*theta) for k in range(N))
    assert abs(cosine-(1-r*mp.cos(theta))/(1-2*r*mp.cos(theta)+r*r)) < mp.mpf("1e-55")
    assert abs(sine-r*mp.sin(theta)/(1-2*r*mp.cos(theta)+r*r)) < mp.mpf("1e-55")
    checks += 3

# (1.40) works for complex |r|<1, whereas (1.41) and (1.42)
# do not arise by taking Re/Im unless r is real.
r, theta = mp.mpc("0.2", "0.3"), mp.mpf("0.9")
z = r*mp.exp(1j*theta)
assert abs(mp.fsum(z**k for k in range(N))-1/(1-z)) < mp.mpf("1e-55")
assert abs(mp.re(1/(1-z))-mp.fsum(r**k*mp.cos(k*theta) for k in range(N))) > mp.mpf("1e-3")
checks += 2

# Finite logarithm of a product requires positive real factors, or
# an explicitly compatible branch.  Two negative factors are a counterexample
# to blindly using the principal complex logarithm.
factors = [mp.mpf("0.8"), mp.mpf("1.35"), mp.mpf("1.1")]
assert abs(mp.log(mp.fprod(factors))-mp.fsum(mp.log(x) for x in factors)) < mp.mpf("1e-55")
assert abs(mp.log(-1)+mp.log(-1)-2j*mp.pi) < mp.mpf("1e-55")
checks += 2

# (3.109): the upper/lower analytic-continuation boundary values
# have the same real part, and differ by 2*pi*i*log(w).
for w in map(mp.mpf, ("1.25", "2", "5", "12")):
    expected = mp.pi**2/3 - mp.log(w)**2/2 - mp.polylog(2, 1/w)
    up = mp.polylog(2, mp.mpc(w, mp.mpf("1e-38")))
    down = mp.polylog(2, mp.mpc(w, mp.mpf("-1e-38")))
    assert abs(mp.re(up)-expected) < mp.mpf("1e-35"), w
    assert abs(mp.re(down)-expected) < mp.mpf("1e-35"), w
    assert abs(up-down-2j*mp.pi*mp.log(w)) < mp.mpf("1e-35"), w
    checks += 3

root = Path(__file__).resolve().parents[1]
one = root/"chapters/ch01-01-cont.tex"
three = root/"chapters/ch03-02-circle-c.tex"
if one.is_file() and three.is_file():
    one_text = one.read_text(encoding="utf-8")
    three_text = three.read_text(encoding="utf-8")
    for tag, required in (
        ("1.40", r"\qquad |r|<1."),
        ("1.41", r"\qquad r\in(-1,1)."),
        ("1.42", r"\qquad r\in(-1,1)."),
        ("1.47", r"\qquad a_k>-1"),
    ):
        formula = one_text.split(r"\tag{" + tag + "}")[0].rsplit(r"\begin{equation}", 1)[-1]
        assert required in formula, (tag, required)
        checks += 1
    formula = three_text.split(r"\tag{3.109}")[0].rsplit(r"\begin{equation}", 1)[-1]
    assert r"\operatorname{Re}\operatorname{Li}_2(w\pm i0)" in formula
    assert r"\qquad w>1" in formula
    checks += 1

print("PASS QC6: convergence/product/dilog branches", checks, "independent assertions")
