#!/usr/bin/env python3
"""Original PDF pp221-232, Ch6.1: 44 equations and independently verified asymptotics."""
from pathlib import Path
import re
import mpmath as mp
mp.mp.dps=45
P=mp.pi
ROOT=Path(__file__).resolve().parents[1]
count=0
def close(name,a,b,tol="1e-21"):
    global count
    assert abs(a-b)<mp.mpf(tol),(name,a,b,a-b)
    count+=1

# Exact Watson-lemma test, not only matching symbolic series.
for s in [mp.mpf(".3"),mp.mpf("1.5"),mp.mpf(4)]:
    lhs=mp.quad(lambda t:mp.exp(-s*t)*mp.sin(mp.sqrt(t)),[0,.5,2,8,mp.inf])
    rhs=mp.sqrt(P)/2*s**(-mp.mpf("1.5"))*mp.exp(-1/(4*s))
    close("6.19",lhs,rhs)

# Source (6.27): first two non-leading asymptotic Bessel coefficients.
for z in [mp.mpf(15),mp.mpf(25),mp.mpf(40)]:
    rhs=mp.exp(z)/mp.sqrt(2*P*z)*(1-3/(8*z)-15/(128*z*z))
    assert abs(mp.besseli(1,z)-rhs)/mp.besseli(1,z)<1/z**3
    count+=1

# Divergent Stieltjes series: x^5 scaled remainder tends to 24.
for x in [mp.mpf(40),mp.mpf(100),mp.mpf(300)]:
    lhs=mp.exp(x)*mp.e1(x)
    rem=x**5*(lhs-(1/x-1/x**2+2/x**3-6/x**4))
    assert 0<rem<24 and abs(rem-24)<1300/x
    count+=1

# (6.26) Watson leading three terms, next coefficient -23 sqrt(pi)/24.
for t in [mp.mpf(20),mp.mpf(40),mp.mpf(80)]:
    lhs=mp.quad(lambda x:mp.sin(mp.sqrt(x*(1-x)))*mp.exp(-t*x),[0,.3,.7,1])
    approx=mp.sqrt(P)/2*t**(-mp.mpf("1.5"))*(1-1/t+1/(2*t*t))
    remainder=t**(mp.mpf("4.5"))*(lhs-approx)
    assert abs(remainder+23*mp.sqrt(P)/24)<mp.mpf(4)/t
    count+=1

# (6.40): the remainder actually starts at 5/(2n^5).
for n in [40,80,160]:
    N=mp.mpf(n)
    exact=mp.quad(lambda x:x**n/(1+x*x),[0,.75,1])
    rem=N**5*(exact-1/(2*N)+1/(2*N**3))
    assert abs(rem-mp.mpf("2.5"))<40/N**2
    count+=1

# Last Laplace-method example (6.44), leading relative error O(1/M).
for M in [20,35]:
    z=mp.mpf(M)
    exact=mp.quad(lambda t:t*mp.sin(t)*(mp.erf(t)/t)**M,
                  [mp.mpf("1e-29"),.1,.4,1,2,4,10,mp.inf])
    approx=(mp.mpf(".5")*(2/mp.sqrt(P))**(M-1)*
            (z/3)**(-mp.mpf("1.5")))
    assert abs(exact/approx-1)<1/z
    count+=1

a=(ROOT/"chapters/ch06-01-asymptotic-a.tex").read_text("utf-8")
b=(ROOT/"chapters/ch06-01-asymptotic-b.tex").read_text("utf-8")
whole=a+"\n"+b
for k in range(1,45):
    tag=rf"\tag{{6.{k}}}\label{{eq:6.{k}}}"
    assert whole.count(tag)==1,(k,whole.count(tag))
for path,src in [("a",a),("b",b)]:
    stack=[]
    for act,env in re.findall(r"\\(begin|end)\{([^}]+)\}",src):
        if act=="begin":stack.append(env)
        else:assert stack and stack.pop()==env,(path,env)
    assert not stack,(path,stack)
assert "z^{-2/5}" in b and "z^{1/5}" in b and "z^{-3/5}" in b
assert r"\frac{e^{-1/(4s)}}{2s}" in a
assert r"\tfrac5{2n^5}" in b
print("PASS original PDF221-232",count,"numeric checks and 44 numbered equations")
