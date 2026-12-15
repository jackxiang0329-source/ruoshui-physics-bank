#!/usr/bin/env python3
"""QC6 Chapter 2 Exercises 2.2–2.3: exact six-segment contour geometry.

Checks:
 - Both Table 2.1 and Table 2.2 form correctly oriented closed contours.
 - The full six-segment integrals of analytic functions vanish.
 - The corrected finite-parameter arctangent identity (2.11) is exact.
 - Merely assuming R>1 fails when the inner indentation reaches outside.
"""
from pathlib import Path
import mpmath as mp

mp.mp.dps = 50


def integral_on_piece(f, p):
    lo, hi, z, dz = p
    return mp.quad(lambda t: f(z(t))*dz(t), [lo, hi])


def check_case(eps_a, eps_r, radius):
    d = mp.sqrt(eps_r**2-eps_a**2)
    h = mp.sqrt(radius**2-eps_a**2)
    delta = mp.asin(eps_a/eps_r)
    eta = mp.asin(eps_a/radius)
    assert 0 < eps_a < eps_r < 1 and radius > 1+eps_r
    assert h > 1+d

    pole_parts = [
        (-radius, -eps_a, lambda x: x, lambda x: 1),
        (0, 1-d, lambda y: -eps_a+1j*y, lambda y: 1j),
        (3*mp.pi/2-delta, -mp.pi/2+delta,
         lambda t: 1j+eps_r*mp.exp(1j*t),
         lambda t: 1j*eps_r*mp.exp(1j*t)),
        (1-d, 0, lambda y: eps_a+1j*y, lambda y: 1j),
        (eps_a, radius, lambda x: x, lambda x: 1),
        (0, mp.pi, lambda t: radius*mp.exp(1j*t),
         lambda t: 1j*radius*mp.exp(1j*t)),
    ]
    branch_parts = [
        (-radius, radius, lambda x: x, lambda x: 1),
        (0, mp.pi/2-eta, lambda t: radius*mp.exp(1j*t),
         lambda t: 1j*radius*mp.exp(1j*t)),
        (h, 1+d, lambda y: eps_a+1j*y, lambda y: 1j),
        (mp.pi/2-delta, -3*mp.pi/2+delta,
         lambda t: 1j+eps_r*mp.exp(1j*t),
         lambda t: 1j*eps_r*mp.exp(1j*t)),
        (1+d, h, lambda y: -eps_a+1j*y, lambda y: 1j),
        (mp.pi/2+eta, mp.pi, lambda t: radius*mp.exp(1j*t),
         lambda t: 1j*radius*mp.exp(1j*t)),
    ]
    for parts in (pole_parts, branch_parts):
        ends = [(z(lo), z(hi)) for lo, hi, z, _ in parts]
        for i in range(6):
            assert abs(ends[i][1]-ends[(i+1)%6][0]) < mp.mpf("1e-45")

    pole_integrand = lambda z: 1/(1+z*z)
    pole_sum = mp.fsum(
        integral_on_piece(pole_integrand, part) for part in pole_parts
    )
    assert abs(pole_sum) < mp.mpf("1e-40"), pole_sum

    branch_integrand = lambda z: mp.log(1+z*z)/(1-1j*z)**2
    branch_sum = mp.fsum(
        integral_on_piece(branch_integrand, part) for part in branch_parts
    )
    assert abs(branch_sum) < mp.mpf("1e-35"), branch_sum

    direct = -4*eps_a*mp.quad(
        lambda y: y/((1+eps_a**2-y*y)**2+4*eps_a**2*y*y),
        [0, 1-d],
    )
    explicit = (
        mp.atan((eps_a**2-1)/(2*eps_a))
        -mp.atan(((1-d)**2+eps_a**2-1)/(2*eps_a))
    )
    assert abs(direct-explicit) < mp.mpf("1e-42"), (direct, explicit)
    print("parameters:", eps_a, eps_r, radius,
          "pole contour:", mp.nstr(abs(pole_sum), 8),
          "branch contour:", mp.nstr(abs(branch_sum), 8),
          "eq2.11 error:", mp.nstr(abs(direct-explicit), 8))


check_case(mp.mpf(".10"), mp.mpf(".3"), mp.mpf("2"))
check_case(mp.mpf(".04"), mp.mpf(".2"), mp.mpf("3"))

# 0<eA<eR<1<R is insufficient: the inner disk extends outside |z|=R.
invalid_a = mp.mpf(".1")
invalid_r = mp.mpf(".5")
invalid_R = mp.mpf("1.1")
assert 0 < invalid_a < invalid_r < 1 < invalid_R
assert invalid_R < 1+invalid_r
invalid_h = mp.sqrt(invalid_R**2-invalid_a**2)
invalid_d = mp.sqrt(invalid_r**2-invalid_a**2)
assert invalid_h < 1+invalid_d

root = Path(__file__).resolve().parents[1]
a = (root / "chapters/ch02-01-poles.tex").read_text(encoding="utf-8")
b = (root / "chapters/ch02-02-branch-points.tex").read_text(encoding="utf-8")
problems = (root / "chapters/ch02-problems.tex").read_text(encoding="utf-8")
for src in (a, b):
    assert r"R>1+\varepsilon_R" in src
for marker in (
    "习题 2.2 两张围道参数表的逐端点验证",
    "习题 2.3 式(2.11)反正切恒等式的逐步验证",
):
    assert marker in problems, marker
assert r"\arctan\frac{\varepsilon_A^2-1}" in problems
assert "遗漏条件的显式反例" in problems
print("PASS: both six-segment contours, exact (2.11), and invalid-radius regression")
