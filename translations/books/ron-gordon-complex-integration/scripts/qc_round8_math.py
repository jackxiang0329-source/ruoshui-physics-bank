#!/usr/bin/env python3
"""Independent mathematical regression for Ron Gordon, PDF pages 221–255.

Run: python3 scripts/qc_round8_math.py (requires mpmath).
These tests are selected checks, not proof of all 129 chapter equations.
"""
import mpmath as mp

mp.mp.dps = 50
L = mp.log(2)
phi = (1 + mp.sqrt(5)) / 2


def close(label, actual, expected, tol=mp.mpf("1e-38")):
    err = abs(actual - expected)
    print(f"{label}: error={mp.nstr(err, 8)}")
    assert err < tol, f"{label}: {actual} != {expected}"


# (6.17) is missing a factor 1/2 in the original printing.
for s in (mp.mpf("0.7"), mp.mpf("1"), mp.mpf("3")):
    val = mp.quad(lambda u: 2*u*mp.exp(-s*u*u)*mp.sin(u), [0, 1, mp.inf])
    right = mp.sqrt(mp.pi)*mp.exp(-1/(4*s))/(2*s**mp.mpf("1.5"))
    close(f"6.17 s={s}", val, right)
    assert abs(val-2*right) > mp.mpf("0.1")

# (6.40) can be sharpened from O(n^-4) to 5/(2n^5)+O(n^-7).
for n in (80, 160):
    val = mp.quad(lambda u: u**n/(1+u*u), [0, 1])
    scaled = n**5*(val-1/(2*mp.mpf(n))+1/(2*mp.mpf(n)**3))
    print(f"6.40 n={n}: scaled remainder={mp.nstr(scaled, 18)}")
    assert abs(scaled-mp.mpf("2.5")) < mp.mpf("0.01")

# (6.44): original coefficient is algebraically correct.
for M in (48, 96):
    val = mp.quad(lambda t: t*mp.sin(t)*(mp.erf(t)/t)**M if t else mp.mpf(0),
                  [0, mp.mpf("0.25"), 1, 3, mp.inf])
    lead = mp.mpf("0.5")*(2/mp.sqrt(mp.pi))**(M-1)*(mp.mpf(M)/3)**(-mp.mpf("1.5"))
    same = (2/mp.sqrt(mp.pi))**M*mp.sqrt(mp.pi)/4*(mp.mpf(3)/M)**mp.mpf("1.5")
    close(f"6.44 coefficient M={M}", lead, same)
    print(f"6.44 M={M}: ratio={mp.nstr(val/lead, 18)}")
    assert abs(val/lead-1) < mp.mpf("0.02")

# (6.61): the second term has coefficient log(x)+1-gamma.
for x in (mp.mpf(1000), mp.mpf(10000)):
    exact = mp.exp(1/x)*mp.e1(1/x)/x
    asym = (mp.log(x)-mp.euler)/x + (mp.log(x)+1-mp.euler)/x**2
    assert abs(exact-asym) < 4*mp.log(x)/x**3

# (6.76), (6.97): direct quadrature.
v76 = mp.quad(lambda t: mp.log(t)**2/mp.sqrt(t*(1-t)),
              [0, mp.mpf(".01"), mp.mpf(".5"), mp.mpf(".99"), 1])
close("6.76", v76, mp.pi**3/3+4*mp.pi*L**2, mp.mpf("1e-20"))
v97 = mp.quad(lambda t: mp.log(t)*mp.log(1-t), [0, mp.mpf(".5"), 1])
close("6.97", v97, 2-mp.pi**2/6)

# (6.120), (6.127)-(6.129): alternating signs and gamma_1<0.
g1 = mp.stieltjes(1)
assert g1 < 0
S = mp.diff(mp.altzeta, 1, 2)
closed = L**3/3-mp.euler*L**2-2*g1*L
close("6.120", S, closed)
close("6.129", -S, -closed)

# Epilogue: the +4z^3 quartic has negative-real-part roots.
r = phi+mp.sqrt(phi)
theta = mp.pi-mp.atan(mp.sqrt(phi))
close("Epilogue cosine", mp.cos(theta), -1/phi)
close("Epilogue Vieta", (r+1/r)*mp.cos(theta), -2)
z = r*mp.exp(1j*theta)
close("Epilogue quartic", z**4+4*z**3+10*z**2+4*z+1, 0)

# Final integral matches the exact arccot closed form.
integrand = lambda v: 8*(v*v-1)*(v**4-6*v*v+1)/(v**8+4*v**6+70*v**4+4*v*v+1)*mp.log(v)
val = mp.quad(integrand, [0, mp.mpf(".1"), 1, 10, mp.inf])
close("Epilogue integral", val, 4*mp.pi*mp.acot(mp.sqrt(phi)))
print("PASS: selected eighth-round numerical and symbolic checks.")
