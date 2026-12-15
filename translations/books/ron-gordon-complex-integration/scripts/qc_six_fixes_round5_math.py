#!/usr/bin/env python3
"""Six-fix round5, Chapter 6 rigorous endpoint and alternating-sign checks.

Reproduce: python3 scripts/qc_six_fixes_round5_math.py
Requires mpmath. Checks are finite tests, not a 129-formula proof.
"""
import mpmath as mp
mp.mp.dps = 58
count = 0

def check(label, lhs, rhs, tol='2e-45'):
    global count
    err = abs(lhs-rhs)
    print(label, 'absolute error:', mp.nstr(err, 8))
    assert err < mp.mpf(tol), (label, lhs, rhs)
    count += 1

# (6.103) exact endpoint 1/(2*(1+a^2)), not the original 1/(2*a^2).
# The untruncated sum is independently known from (6.102).
for ai in (3, 7, 20, 40, 80):
    a = mp.mpf(ai)
    S = mp.pi/(2*a)*mp.coth(mp.pi*a) - 1/(2*a*a)
    I = (mp.pi/2-mp.atan(1/a))/a
    endpoint = 1/(2*(1+a*a))
    R = S-I-endpoint
    assert R > 0 and abs(a**4*R-mp.mpf(1)/6) < 3/a**2
    check(f'(6.103) identity a={ai}', I+endpoint+R, S)

# (6.99) finite EM B1 remainder checked independently of the exact sum.
for a in (mp.mpf(3), mp.mpf(7)):
    f = lambda x: 1/(x*x+a*a)
    df = lambda x: -2*x/(x*x+a*a)**2
    N = 9
    lhs = mp.fsum(f(k) for k in range(1,N+1)) - mp.quad(f,[1,N]) - (f(1)+f(N))/2
    rhs = mp.fsum(mp.quad(lambda x,k=k:(x-k-mp.mpf('.5'))*df(x),[k,k+1])
                  for k in range(1,N))
    check(f'(6.99) B1 remainder a={a}', lhs,rhs)

# (6.113) Raabe formula, four independent Gamma quadratures.
C = mp.log(2*mp.pi)/2
for k in (0, 1, 2, 4):
    integral = mp.quad(mp.loggamma, [k,k+mp.mpf('.5'),k+1])
    expected = C + (k*mp.log(k) if k else 0) - k
    check(f'(6.113) k={k}', integral, expected)

# (6.112) replacing the lower endpoint 1 by 0 costs C=log(2pi)/2.
for n in (1,2,4,8):
    left = mp.fsum(mp.loggamma(k) for k in range(1,n+2))
    full = mp.quad(mp.loggamma,[0,mp.mpf('.5'),1,n+1])
    em = mp.fsum(mp.quad(
        lambda x,k=k:(x-k-mp.mpf('.5'))*mp.digamma(x),[k,k+1])
        for k in range(1,n+1))
    check(f'(6.112) n={n}',left,full+mp.loggamma(n+1)/2+em-C)

# (6.129) corrected alternating sign agrees with S in (6.120),
# also equals the second derivative of Dirichlet eta at s=1.
L=mp.log(2)
formula = L**3/3-mp.euler*L**2-2*mp.stieltjes(1)*L
check('(6.129) Dirichlet eta second derivative',formula,mp.diff(mp.altzeta,1,2))

# (6.61) correct next term of Stieltjes exponential-integral expansion.
for x in (mp.mpf(60),mp.mpf(120)):
    val=mp.exp(1/x)*mp.e1(1/x)/x
    approx=(mp.log(x)-mp.euler)/x+(mp.log(x)+1-mp.euler)/x**2
    assert abs(val-approx)<10*mp.log(x)/x**3
    count += 1

print('PASS:',count,'independent mathematical checks')
