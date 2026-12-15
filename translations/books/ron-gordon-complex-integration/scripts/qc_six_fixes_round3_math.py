#!/usr/bin/env python3
"""Six-fix batch 3: independently verify repaired Ch1/Ch3 formulae.
Run: python3 scripts/qc_six_fixes_round3_math.py (requires mpmath).
Numeric cases supplement, but never replace, the analytical proofs.
"""
import mpmath as mp
mp.mp.dps=50
checks=0
def test(label,got,want,tol="1e-28"):
    global checks
    e=abs(got-want)
    print(label,mp.nstr(e,8))
    assert e<mp.mpf(tol),(label,got,want)
    checks+=1

# (1.56): finite regularization r<1 permits a uniformly convergent
# geometric series. Abel limit as r ->1 gives pi/4.
for r in map(mp.mpf,(".3",".6",".8")):
    finite=mp.fsum((-1)**k*r**(2*k)/(2*k+1) for k in range(400))
    test("(1.56) Abel series",finite,mp.atan(r)/r,"1e-35")
test("(1.56) endpoint",mp.atan(mp.mpf(1)),mp.pi/4)

# (3.4a), both holomorphic regions of the complex a-plane.
for a in (mp.mpf(".25"),mp.mpf("2"),mp.mpf("-2"),
          mp.mpc(".3",".4"),mp.mpc("1.5",".5")):
    val=mp.quad(lambda x:x*mp.sin(x)/(1+a*a-2*a*mp.cos(x)),
                [0,mp.pi/2,mp.pi])
    exact=mp.pi*(mp.log(1+a) if abs(a)<1 else mp.log(1+1/a))/a
    test("Exercise 3.4(a) parameter="+str(a),val,exact)

# (3.5): Fourier coefficient integral yields a dilogarithm.
for p,q in ((mp.mpf(2),mp.mpf(1)),
            (mp.mpf("1.5"),mp.mpf("-.8")),
            (mp.mpf(3),mp.mpf(".05"))):
    D=mp.sqrt(p*p-q*q)
    rho=q/(p+D)
    integral=mp.quad(lambda x:x*x/(p-q*mp.cos(x)),[0,mp.pi])
    closed=(mp.pi**3/3+4*mp.pi*mp.polylog(2,-rho))/D
    test("Exercise 3.5",integral,closed)
# Counterexample under printed condition p>q only:
p,q=mp.mpf(-1),mp.mpf(-2)
assert p>q and abs(p-q*mp.cos(mp.pi/3))<mp.mpf("1e-45")
assert abs(q*mp.sin(mp.pi/3))>mp.mpf(".5")  # simple pole

# (3.7): derivative of Beta integral with m>-1, n>m+1.
for m,n in ((mp.mpf(0),mp.mpf(2)),
            (mp.mpf(".5"),mp.mpf(3)),
            (mp.mpf(2),mp.mpf(4))):
    v=mp.quad(lambda x:x**m*mp.log(x)/(1+x**n),[0,1,mp.inf])
    theta=mp.pi*(m+1)/n
    w=-mp.pi**2/n**2*mp.csc(theta)*mp.cot(theta)
    test("Exercise 3.7",v,w)

# Exercise 3.1(c): beta=+-1 has a removable zero at x=1.
for h in map(mp.mpf,("1e-3","1e-5","1e-7")):
    l=mp.log1p(h)
    test("Exercise 3.1(c) removable quadratic",l*l/(h*h),1,"2e-3")
    assert abs(l**4/h**2)<mp.mpf("1e-5")

# (3.154): the printed infinite sum has nonvanishing summands;
# there cannot be an ordinary limiting residue series.
assert abs(mp.cos(2*mp.sqrt(3)*mp.pi*100)
           -(2*mp.cos(mp.sqrt(3)*mp.pi*100)**2-1))<mp.mpf("1e-45")
assert max(abs(mp.cos(mp.sqrt(3)*mp.pi*k))
           for k in range(100,121))>mp.mpf(".9")
print("PASS:",checks,"numeric mathematical comparisons; nonconvergence checks")
