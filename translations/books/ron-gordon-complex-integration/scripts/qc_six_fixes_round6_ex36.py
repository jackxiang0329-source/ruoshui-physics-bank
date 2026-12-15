#!/usr/bin/env python3
"""QC6 Exercise 3.6: unit-circle contour with a pole on the cut,
and the real boundary value of the dilogarithm inversion identity.
"""
from pathlib import Path
import mpmath as mp

mp.mp.dps = 70
pi = mp.pi
z0 = mp.sqrt(2)-1
z0inv = 1/z0


def pv_rational_log(alpha):
    """PV integral with the simple pole at x=z0 removed analytically."""
    # P(x)=(x-z0)(x+z0)(x-z0inv)(x+z0inv)=x^4-6x^2+1.
    # f(x)=g(x)/(x-z0); c=g(z0) is the residue coefficient.
    def g(x):
        return x**(1+alpha)/((x+z0)*(x-z0inv)*(x+z0inv))

    c = g(z0)
    gp = mp.diff(g, z0)

    def regular_part(x):
        if abs(x-z0) < mp.mpf("1e-25"):
            return gp
        return (g(x)-c)/(x-z0)

    regular_integral = mp.quad(regular_part, [0, z0, 1])
    return regular_integral + c*mp.log((1-z0)/z0)


def check_396():
    alphas = [
        mp.mpf("-0.4"), mp.mpf("0"), mp.mpf("0.2"),
        mp.mpf("0.7"), mp.mpf("1"), mp.mpf("1.3"),
        mp.mpf("1.7"), mp.mpf("2.1"),
    ]
    results = []
    for alpha in alphas:
        lhs = mp.quad(
            lambda x: mp.cos(alpha*x)/(1+mp.sin(x)**2),
            [-pi, 0, pi],
        )
        pv = pv_rational_log(alpha)
        rhs = (
            -8*mp.sin(pi*alpha)*pv
            + pi/mp.sqrt(2)*z0**alpha*(1+mp.cos(pi*alpha))
        )
        error = abs(lhs-rhs)
        assert error < mp.mpf("1e-45"), (alpha, error)
        results.append((alpha, error))
    return results


def li2_real_boundary(w):
    # Real part of either boundary value is the integral of log|1-wt|.
    pole = 1/w
    return -mp.quad(
        lambda t: mp.log(abs(1-w*t))/t,
        [0, pole, 1],
    )


def check_3109():
    eps = mp.mpf("1e-60")
    values = [mp.mpf("1.1"), mp.mpf("2"), mp.mpf("5"), mp.mpf("12")]
    results = []
    for w in values:
        rhs = pi**2/3-mp.log(w)**2/2-mp.polylog(2, 1/w)
        pv_value = li2_real_boundary(w)
        upper = mp.polylog(2, mp.mpc(w, eps))
        lower = mp.polylog(2, mp.mpc(w, -eps))
        errors = (
            abs(pv_value-rhs),
            abs(mp.re(upper)-rhs),
            abs(mp.re(lower)-rhs),
            abs(mp.im(upper)-pi*mp.log(w)),
            abs(mp.im(lower)+pi*mp.log(w)),
        )
        assert max(errors) < mp.mpf("1e-55"), (w, errors)
        results.append((w, errors))
    return results


root = Path(__file__).resolve().parents[1]
chapter = root/"chapters/ch03-problems.tex"
text = chapter.read_text(encoding="utf-8")
start = text.index(r"\textbf{习题 3.6(a) 负实轴支割线与双侧极点绕行的完整推导")
end = text.index(r"\medskip\noindent\textbf{3.7}", start)
proof = text[start:end]
for required in (
    r"z_0=\sqrt2-1",
    r"r_++r_-",
    r"I_{\rm cut}",
    r"I_{\rm ind}",
    r"2\pi i\,r_0",
    r"\operatorname{Re}\operatorname{Li}_2(w\pm i0)",
    r"\operatorname{Im}\operatorname{Li}_2(w\pm i0)",
    r"\pm i\pi\log w",
    "非原书内容",
):
    assert required in proof, required

print("PASS QC6 Exercise 3.6(a):")
for alpha, error in check_396():
    print("  alpha =", mp.nstr(alpha, 6),
          "absolute error =", mp.nstr(error, 8))

print("PASS QC6 Exercise 3.6(b):")
for w, errors in check_3109():
    print("  w =", mp.nstr(w, 6),
          "max boundary/integral error =", mp.nstr(max(errors), 8))

print("PASS: exact source proof markers and both independent numerical regressions")
