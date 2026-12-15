"""Independent numerical regression for QC round 4, original PDF pp. 92-118.

Run: python -m pip install mpmath; python scripts/qc_round4_math.py
Numerical tests are NOT proofs of every formula or branch choice.
"""
import mpmath as mp

mp.mp.dps = 55
tol = mp.mpf("1e-24")


def check(label, actual, expected):
    err = abs(actual - expected)
    print(f"{label}: abs_error={mp.nstr(err, 7)}")
    assert err < tol, (label, actual, expected)


check("(3.133)", mp.quad(lambda x: x**2/(1+x**7), [0, 1, mp.inf]),
      mp.pi/7/mp.sin(3*mp.pi/7))

for a_s, b_s, c_s in [("0.28", "0.35", "1.5"),
                       ("0.3", "0.2", "1"),
                       ("-0.2", "0.6", "1.2")]:
    a, b, c = [mp.mpf(s) for s in (a_s, b_s, c_s)]
    I1 = mp.quad(lambda x: mp.sinh(a*x)*mp.sinh(b*x)/mp.cosh(c*x),
                 [-mp.inf, 0, mp.inf])
    I2 = mp.quad(lambda x: mp.cosh(a*x)*mp.cosh(b*x)/mp.cosh(c*x),
                 [-mp.inf, 0, mp.inf])
    A, B = mp.pi*a/c, mp.pi*b/c
    lhs1 = (1+mp.cos(A)*mp.cos(B))*I1 - mp.sin(A)*mp.sin(B)*I2
    lhs2 = -mp.sin(A)*mp.sin(B)*I1 + (1+mp.cos(A)*mp.cos(B))*I2
    rhs1 = -2*mp.pi/c*mp.sin(A/2)*mp.sin(B/2)
    rhs2 = 2*mp.pi/c*mp.cos(A/2)*mp.cos(B/2)
    check("(3.142) corrected", lhs1, rhs1)
    check("(3.143) corrected", lhs2, rhs2)
    wrong_lhs1 = (1+mp.cos(A/2)*mp.cos(B/2))*I1 - mp.sin(A/2)*mp.sin(B/2)*I2
    assert abs(wrong_lhs1-rhs1) > mp.mpf("0.1"), "old half-angle equation unexpectedly passed"
    check("(3.149)", I1, mp.pi/(2*c) *
          (mp.sec(mp.pi*(a+b)/(2*c))-mp.sec(mp.pi*(a-b)/(2*c))))

f = lambda x: mp.exp(1j*mp.pi*x*x)/(1+2*mp.cosh(2*mp.pi*x/mp.sqrt(3)))
J = mp.quad(f, [0, mp.mpf("0.5"), 1, 2, 4, 8, 16, mp.inf])
check("(3.166)", mp.re(J), (2+mp.sqrt(2)-mp.sqrt(6))/8)
check("(3.167)", mp.im(J), (mp.sqrt(2)+mp.sqrt(6)-2*mp.sqrt(3))/8)
check("(3.175)", mp.beta(mp.mpf(5)/2, mp.mpf(1)/2), 3*mp.pi/8)
check("(3.185)", mp.quad(lambda x: mp.log(x)/mp.sqrt(x*(1-x)), [0, mp.mpf("0.5"), 1]),
      -2*mp.pi*mp.log(2))
check("(3.213)", mp.nsum(lambda n: (-1)**(n+1)/(n**3*mp.sinh(mp.pi*n)),
                          [1, mp.inf]), mp.pi**3/360)

# Source (3.154): e^{-3 pi i k^2} e^{-pi i k}=(-1)^{k(k+1)}=1.
assert all((k*(k+1)) % 2 == 0 for k in range(100))
print("(3.154): residue series reduces to sum cos(sqrt(3)*pi*k), divergent.")
print("All tested numerical identities passed. This is not a full book build.")
