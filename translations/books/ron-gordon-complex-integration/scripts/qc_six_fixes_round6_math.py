#!/usr/bin/env python3
"""Independent QC6 checks for reflowed formulas and PDF anchor source hooks.

Does not replace full-tree check_sources.py or PDF preflight.
"""
from pathlib import Path
import mpmath as mp

mp.mp.dps = 60
root = Path(__file__).resolve().parents[1]
checks = 0
for x0, y0 in (("0.6", "0.7"), ("1.2", "0.3"), ("0.5", "1.0")):
    x, y, a = mp.mpf(x0), mp.mpf(y0), mp.mpf("0.4")
    terms = range(1, 80)
    # Exactly the two split sums in the revised (5.123) and (5.124).
    sin_sum = mp.fsum(mp.exp(-a*a*n*n) * x *
                      (1-mp.cos(2*x*y)*mp.cosh(2*a*n*y)) /
                      (x*x+a*a*n*n) for n in terms)
    sin_sum += mp.fsum(mp.exp(-a*a*n*n)*a*n*mp.sin(2*x*y)*
                       mp.sinh(2*a*n*y)/(x*x+a*a*n*n) for n in terms)
    cos_sum = mp.fsum(mp.exp(-a*a*n*n)*x*mp.sin(2*x*y)*
                       mp.cosh(2*a*n*y)/(x*x+a*a*n*n) for n in terms)
    cos_sum += mp.fsum(mp.exp(-a*a*n*n)*a*n*mp.cos(2*x*y)*
                       mp.sinh(2*a*n*y)/(x*x+a*a*n*n) for n in terms)
    scale = 2*a/mp.pi*mp.exp(-x*x)
    predicted_sin = scale*((1-mp.cos(2*x*y))/(2*x)+sin_sum)
    predicted_cos = scale*(mp.sin(2*x*y)/(2*x)+cos_sum)
    exact_sin = 2/mp.sqrt(mp.pi)*mp.exp(-x*x)*mp.quad(
        lambda u: mp.exp(u*u)*mp.sin(2*x*u), [0, y])
    exact_cos = 2/mp.sqrt(mp.pi)*mp.exp(-x*x)*mp.quad(
        lambda u: mp.exp(u*u)*mp.cos(2*x*u), [0, y])
    for label, lhs, rhs in (("5.123", predicted_sin, exact_sin),
                            ("5.124", predicted_cos, exact_cos)):
        error = abs(lhs-rhs)
        assert error < mp.mpf("1e-24"), (label, x, y, error)
        checks += 1

q = mp.sqrt(2)
a = mp.polylog(2, q-1)
b = mp.polylog(2, 1-q)
c = mp.polylog(2, -1-q)
old = (1+1/q)*(a-mp.polylog(2, -(q-1))) - (1-1/q)*(
    mp.pi**2/3-mp.log(q+1)**2/2-a-mp.polylog(2, -(q+1)))
new = (1+1/q)*(a-b) - (1-1/q)*(
    mp.pi**2/3-mp.log(q+1)**2/2-a-c)
assert abs(old-new) < mp.mpf("1e-55")
checks += 1

# The source (3.114) is a Cauchy principal value at sqrt(2)-1.
# Symmetric exclusions converge linearly to the dilogarithm expression.
pole = q-1
integrand = lambda t: 8*t*t*mp.log(t)/(t**4-6*t*t+1)
for eps0 in ("1e-5", "1e-6"):
    eps = mp.mpf(eps0)
    pv = mp.quad(integrand, [0, pole-eps]) + mp.quad(integrand, [pole+eps, 1])
    assert abs(pv-new) < eps, (eps, pv, new)
    checks += 1


# Source-only regression: printed tags unchanged; internal hyperref
# destination counter advances before every tagged equation environment.
if (root/'main.tex').exists():
    main = (root/'main.tex').read_text(encoding='utf-8')
    for hook in (r'\AtBeginEnvironment{equation}{\stepcounter{equation}}',
                 r'\AtBeginEnvironment{align}{\stepcounter{equation}}'):
        assert hook in main, hook
        checks += 1
    erf = (root/'chapters/ch05-05-complex-erf-laplace-intro.tex').read_text(encoding='utf-8')
    for tag in ('5.123', '5.124'):
        assert erf.count(r'\tag{' + tag + '}') == 1
        checks += 1
print('PASS QC6:', checks, 'mathematical and source-anchor checks')
