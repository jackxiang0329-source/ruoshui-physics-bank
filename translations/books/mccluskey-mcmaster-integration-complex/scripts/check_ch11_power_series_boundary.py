#!/usr/bin/env python3
"""Chapter 11 §§11.3.11–11.3.16: positive-radius and t=0 regression.

The checks combine source assumptions, periodic trapezoidal quadrature
of analytic integrals, and independent direct Taylor/Laurent coefficients.
Requires only Python's standard library; no GitHub runner needed.
"""
from pathlib import Path
import cmath
import math

ROOT=Path(__file__).resolve().parents[1]
ch08=(ROOT/'chapters/ch08-intro-taylor.tex').read_text(encoding='utf-8')
source=(ROOT/'chapters/ch11-uniform-series.tex').read_text(encoding='utf-8')
main=(ROOT/'main.tex').read_text(encoding='utf-8')

def check(condition, message):
    if not condition:
        raise AssertionError(message)

for token in (
    r'\input{chapters/ch11-uniform-series}',
):
    check(token in main, 'main.tex lost Chapter 11 uniform series input')
for token in (r'\emph{允许 $z=a$}', '公比为零', r'$w\ne a$'):
    check(token in ch08, 'Chapter 8 kernel lemma does not cover centre: '+token)
for token in (
    "0<r'<r",
    r'0\le t<1',
    r'若取 $z=a$，则 $t=0$',
    r'所有 $n\ge1$ 的展开项均为零',
    r'\boxed{-\frac{I_2}{2\pi i}',
):
    check(token in source, 'Missing Chapter 11 regression source token: '+token)

# §8.2.1 geometric kernel is valid at z=a even though the original
# English lemma unnecessarily excludes this case. w != a and |z| < |w|.
for ang in (0.0,.7,2.1,4.7):
    w=1.3*cmath.exp(1j*ang)
    for z in (0j, .3+.4j):
        direct=1/(w-z)
        series=sum(z**n/w**(n+1) for n in range(75))
        check(abs(series-direct)<1e-13,
              '8.2.1 geometric kernel failed at z=a or interior z')

# Circle integral with CCW parameterization and normalized 1/(2πi).
def coefficient(f, n, radius, count=4096):
    total=0j
    for j in range(count):
        t=2*math.pi*j/count
        w=radius*cmath.exp(1j*t)
        total+=f(w)*w**(-n)
    # f(w)/(w^(n+1)) dw = i f(w) w^(-n) dt
    return total/count

for rho in (.25,.8,1.75):
    # Taylor expansion centre a=0: coefficient a_n=1/n!
    for n in range(8):
        got=coefficient(cmath.exp,n,rho)
        expected=1/math.factorial(n)
        check(abs(got-expected)<2e-10,
              f'11.3.11 Taylor coefficient at n={n}, rho={rho}: {got}')
    # z=a: t=0 is valid. Only the zero-th term survives.
    z=0j
    coeff_sum=sum(coefficient(cmath.exp,n,rho)*z**n for n in range(8))
    check(abs(coeff_sum-1)<1e-12, '11.3.15 expansion centre t=0 failed')
    z=min(.3, .5*rho)  # strictly inside the integration circle
    coeff_sum=sum(coefficient(cmath.exp,n,rho)*z**n for n in range(10))
    check(abs(coeff_sum-cmath.exp(z))<5e-11,
          '11.3.15 Taylor integration/summation at interior z failed')

# A Laurent series with both positive and negative terms, and contour
# radii strictly positive. a_{-3}=1, a_{-1}=2, a_n=1/n! for n>=0.
def laurent(w):
    return w**-3 + 2/w + cmath.exp(w)
for rho in (.23,.79,1.31):
    for n in range(-5,7):
        expected=(1 if n==-3 else 2 if n==-1 else
                  1/math.factorial(n) if n>=0 else 0)
        check(abs(coefficient(laurent,n,rho)-expected)<5e-10,
              f'11.3.12 Laurent coefficient n={n} radius={rho}')
    check(abs(coefficient(laurent,-2,rho))<1e-10,
          'no spurious negative Laurent coefficient')

# At nonzero radius, t=|z|/rho is 0 for z=0 and strictly between 0/1
# for any 0<|z|<rho; never demand a strictly positive t in all cases.
for rho in (.25,1.5):
    for z in (0j,.05,.1j):
        if abs(z)<rho:
            t=abs(z)/rho
            check(0<=t<1, '11.3.15 invalid t range')
print('PASS Chapter 11 §§11.3.11–16: nondegenerate circles, t=0, Taylor/Laurent coefficients')
