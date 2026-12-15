#!/usr/bin/env python3
"""Second independent QC cycle, PDF pp.221--255; selected mathematical regressions.

Run: python3 scripts/qc_second_cycle_round8_math.py (mpmath required).
This is NOT a proof of all 129 chapter-six formulas or a PDF build test.
"""
import mpmath as mp

mp.mp.dps = 48
checks = 0


def close(label, actual, expected, tol=mp.mpf('1e-33')):
    global checks
    err = abs(actual-expected)
    assert err < tol, f'{label}: {mp.nstr(err, 15)} > {tol}'
    checks += 1
    print(f'{label}: abs err={mp.nstr(err, 7)}')


# (6.33)--(6.34): original English (6.34) repeats theta^2;
# corrected Chinese version has theta^4, as required by Gaussian moments.
for power, expected in [(2, mp.sqrt(2*mp.pi)), (4, 3*mp.sqrt(2*mp.pi))]:
    val = mp.quad(lambda t: t**power*mp.exp(-t*t/2), [-mp.inf, 0, mp.inf])
    close(f'Gaussian moment theta^{power}, z=1', val, expected)

# (6.24), (6.26), Figure 6.4: exact Bessel representation and
# the O(t^-9/2) remainder, sampled with enough precision to avoid flattening.
for t in (mp.mpf(2), mp.mpf(5), mp.mpf(10)):
    lhs = mp.quad(lambda x: mp.sin(mp.sqrt(x*(1-x)))*mp.exp(-t*x), [0, mp.mpf('.5'), 1])
    rhs = mp.pi/2*mp.exp(-t/2)*mp.besseli(1, mp.sqrt(t*t-1)/2)/mp.sqrt(t*t-1)
    close(f'6.24 t={t}', lhs, rhs)
errors = []
for t in (2, 3, 4, 5, 8, 10, 15, 20, 30, 50, 80, 100, 150, 200, 300, 500, 800, 1000):
    t = mp.mpf(t)
    exact = mp.pi/2*mp.exp(-t/2)*mp.besseli(1, mp.sqrt(t*t-1)/2)/mp.sqrt(t*t-1)
    approx = mp.sqrt(mp.pi)/2*t**(-mp.mpf('1.5'))*(1-1/t+1/(2*t*t))
    errors.append(abs(exact-approx))
assert all(a>b for a,b in zip(errors, errors[1:])), 'Fig 6.4 error cannot flatten or rise'
checks += 1
close('6.26 remainder coefficient t=1000', errors[-1]*mp.mpf(1000)**mp.mpf('4.5'), mp.mpf('1.7'), mp.mpf('.001'))

# (6.71), (6.74): check constants by independent real quadrature.
R = mp.mpf(10)**6
I1 = mp.asinh(mp.sqrt(R))/mp.sqrt(R)
close('6.71 exact integral', mp.quad(lambda t: 1/mp.sqrt(1+R*t*t), [0, 1/mp.sqrt(R), 1]), I1)
I2 = mp.quad(lambda t: mp.log(t)/mp.sqrt(1+R*t*t), [0, 1/mp.sqrt(R), 1])
L = mp.log(R)
constant = mp.sqrt(R)*I2 + L**2/8 + mp.log(2)*L/2
close('6.74 asymptotic constant', constant, -(mp.pi**2+6*mp.log(2)**2)/12, mp.mpf('2e-7'))

# (6.84)--(6.89): Cauchy contour extraction of six residues,
# independently of the symbolic Laurent-series derivation.
R = mp.mpf(7)
L = mp.log(R)
fs = [
    lambda s: mp.pi*R**(-s)/(s*(1-s)*mp.sin(mp.pi*s)),
    lambda s: -2*mp.pi*R**(-s)*(mp.euler+mp.digamma(-s))/(s*(1-s)*mp.sin(mp.pi*s)),
    lambda s: -mp.pi*R**(-s)/(s*(1-s)**2*mp.sin(mp.pi*s)),
]
expected = [
    (L-1, (L+1)/R),
    (L**2-2*L+2, (L**2-2)/R),
    (-L+2, -(L**2/2+L+mp.pi**2/6+1)/R),
]
for j, fun in enumerate(fs):
    for k, center in enumerate((0, 1)):
        radius = mp.mpf('.1')
        integrand = lambda th: fun(center+radius*mp.exp(1j*th))*radius*mp.exp(1j*th)
        minus_res = -mp.quad(integrand, [0, mp.pi/2, mp.pi, 3*mp.pi/2, 2*mp.pi])/(2*mp.pi)
        close(f'6.{84+2*j+k} Cauchy residue at {center}', minus_res, expected[j][k])

# (6.76), (6.97), (6.117), (6.129): independent values.
val76 = mp.quad(lambda x: mp.log(x)**2/mp.sqrt(x*(1-x)), [0, mp.mpf('.01'), mp.mpf('.5'), mp.mpf('.99'), 1])
close('6.76 beta derivative', val76, mp.pi**3/3+4*mp.pi*mp.log(2)**2, mp.mpf('1e-20'))
val97 = mp.quad(lambda x: mp.log(x)*mp.log(1-x), [0, mp.mpf('.5'), 1])
close('6.97', val97, 2-mp.pi**2/6)
val117 = mp.quad(lambda x: mp.loggamma(x), [0, mp.mpf('.5'), 1])
close('6.117 Raabe integral', val117, mp.log(2*mp.pi)/2)
assert mp.stieltjes(1)<0
close('6.129 sign and Stieltjes constant', -mp.diff(mp.altzeta, 1, 2),
      mp.euler*mp.log(2)**2-mp.log(2)**3/3+2*mp.stieltjes(1)*mp.log(2))

# Epilogue: all eight roots and their rational-function residues.
phi = (1+mp.sqrt(5))/2
r = phi+mp.sqrt(phi)
a = mp.atan(mp.sqrt(phi))
for radius in (r, 1/r):
    for sign in (1, -1):
        for imag_sign in (1, -1):
            z = sign*radius*mp.exp(1j*imag_sign*a)
            poly = z**8+4*z**6+70*z**4+4*z**2+1
            numerator = 8*(z*z-1)*(z**4-6*z*z+1)
            derivative = 8*z**7+24*z**5+280*z**3+8*z
            close('Epilogue root', poly, 0)
            close('Epilogue residue', numerator/derivative, sign)

integrand = lambda v: 8*(v*v-1)*(v**4-6*v*v+1)/(v**8+4*v**6+70*v**4+4*v*v+1)*mp.log(v)
value = mp.quad(integrand, [0, mp.mpf('.1'), 1, 10, mp.inf])
close('Epilogue final integral', value, 4*mp.pi*mp.acot(mp.sqrt(phi)))
print(f'PASS: {checks} checks; these are selective, not a 129-formula proof.')
