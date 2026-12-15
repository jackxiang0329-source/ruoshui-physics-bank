#!/usr/bin/env python3
"""Six-fix batch 4 (Ch4/5): verify repaired distribution and exercise formulas.

Usage: python3 scripts/qc_six_fixes_round4_math.py
Python + mpmath only. Tested independently at 48 digits; this script verifies
sample identities, not all formulas or the eventual printed PDF.
"""
import mpmath as mp

mp.mp.dps = 48
check_count = 0


def check(label, got, expected, tol="1e-30"):
    global check_count
    err = abs(got - expected)
    print(label, "abs_error", mp.nstr(err, 8))
    assert err < mp.mpf(tol), (label, got, expected)
    check_count += 1


# Eq (4.141): -Q_eps*Q_eps=P_(2eps); the integrand is ordinary L1
# for every fixed eps>0. Neither of the old nested PV forms was L1.
for epsilon in (mp.mpf(".15"), mp.mpf(".5")):
    for x in (mp.mpf("0"), mp.mpf(".3"), mp.mpf("-1")):
        kernel = lambda t: -t * (x-t) / (
            mp.pi**2 * (t*t+epsilon**2) * ((x-t)**2+epsilon**2))
        knots = sorted(set([-mp.inf, mp.mpf("0"), x, mp.inf]))
        actual = mp.quad(kernel, knots)
        expected = 2*epsilon/(mp.pi*(x*x+4*epsilon**2))
        check(f"(4.141) x={x},eps={epsilon}", actual, expected)

# Problem 5.11: t=sin^2(theta) removes both algebraic endpoint
# singularities, especially important when b=0.
for a, b in ((mp.mpf(".3"), mp.mpf(".6")),
             (mp.mpf("-1"), mp.mpf(".2")),
             (mp.mpf(".7"), mp.mpf("0"))):
    if b == 0:
        integrand = lambda theta: mp.exp(-(a/mp.sin(theta))**2)
    else:
        integrand = lambda theta: mp.exp(
            -(a/mp.sin(theta))**2-(b/mp.cos(theta))**2)
    I = 2*mp.quad(integrand, [0, mp.pi/4, mp.pi/2])
    J = 2*mp.quad(
        lambda theta: integrand(theta)/mp.sin(theta)**2,
        [0, mp.pi/4, mp.pi/2])
    check("5.11(a) "+str((a,b)), I,
          mp.pi*mp.erfc(abs(a)+abs(b)))
    check("5.11(b) "+str((a,b)), J,
          mp.sqrt(mp.pi)/abs(a)*mp.exp(-(abs(a)+abs(b))**2))
check("5.11(c)",
      mp.quad(lambda t: mp.log(t)*mp.log(1-t),
              [0, mp.mpf(".5"), 1]),
      2-mp.pi**2/6)

# Eq (5.227): the impulse e^-1/2 delta(t-1) is needed.
for si in (1,2,4):
    s = mp.mpf(si)
    continuous = lambda t: mp.exp(-s*t-t/2)*mp.besseli(
        1, mp.sqrt(t*t-1)/2)/(2*mp.sqrt(t*t-1))
    value = mp.exp(-s-mp.mpf(".5")) + mp.quad(
        continuous, [1,2,5,mp.inf])
    check(f"(5.227) Laplace s={s}", value,
          mp.exp(-mp.sqrt(s*s+s)))

# Eq (5.268): Schwartz-Gaussian test via Fourier product/convolution.
# Fourier convention F(k)=int f(x) exp(ikx) dx.
for a,b,c in ((1,2,3),(.4,.6,.7)):
    a,b,c = [mp.mpf(str(z)) for z in (a,b,c)]
    ab = a+b
    spectral = lambda k: (
        mp.sqrt(mp.pi/ab)*mp.sqrt(mp.pi/c)*
        mp.exp(-k*k/(4*ab)-k*k/(4*c))/(2*mp.pi))
    check("(5.268) Schwartz gaussians", mp.quad(
        spectral,[-mp.inf,0,mp.inf]), mp.sqrt(mp.pi/(ab+c)))

# Opposite example: f=g=h=x^(-2/5) 1_(0,1).
# Each squared function has integral 5, triple power x^-6/5
# is non-integrable, so plain L2 assumptions cannot suffice.
assert -6/5 < -1 and mp.quad(lambda x: x**(-mp.mpf("4")/5),
                                [0,1]) > 4

# Eq (5.54)-(5.63): check that the purported PV expansions have
# 1/eps divergent terms and O(eps) remainder, not a finite PV limit.
T, t = mp.mpf(1), mp.mpf(0)
for eps in (mp.mpf(".1"),mp.mpf(".05"),mp.mpf(".025")):
    s = 3*T-t
    f = lambda w: (2j*mp.sin(s*w)/w**3
                   -4j*T*mp.cos(s*w)/w**2)
    # Oscillatory tail numerical test: permissive O(eps) bound.
    value = mp.quad(f,[eps,1,3,10,50,mp.inf])
    asym = 2j*(T-t)/eps+mp.pi*1j*(3*T-t)*(T+t)/2
    residual = abs(value-asym)
    print("(5.58) eps", eps, "residual", mp.nstr(residual,10))
    assert residual < 12*eps
    check_count += 1


# Problem 5.2(d) PV Fourier: compute finite-range symmetric PV via
# subtracting the singular constant, then bound/observe the tails.
# The full infinite PV is pi/sqrt(3)*sgn(k)*exp(-ik)*sin(sqrt(3)k).
root_minus=-1-mp.sqrt(3)
root_plus=-1+mp.sqrt(3)
L=mp.mpf(100)
for kval in (".6","1.1","-.8"):
    k=mp.mpf(kval)
    def finite_pv(root):
        fun=lambda x: (mp.exp(1j*k*root)*
              mp.expm1(1j*k*(x-root))/(x-root)
              if x!=root else 1j*k*mp.exp(1j*k*root))
        knots=([-L,root,0,L] if root<0 else [-L,0,root,L])
        return (mp.quad(fun,knots)
           +mp.exp(1j*k*root)*mp.log(abs((L-root)/(L+root))))
    val=(finite_pv(root_minus)-finite_pv(root_plus))/(2*mp.sqrt(3))
    exact=(mp.pi/mp.sqrt(3)*mp.sign(k)
           *mp.exp(-1j*k)*mp.sin(mp.sqrt(3)*k))
    check(f"5.2(d) principal-value Fourier k={k}",
          val,exact,"4e-4") # finite-window, not infinite-tail exact

print("PASS",check_count,"independent comparisons/checks")
