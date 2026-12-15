#!/usr/bin/env python3
"""Chapter 3 exercises 3.7--3.12: independent numerical cross-validation.

Checks answers separately from source expression matching; does not claim
every supplementary solution has a fully formal source-derived proof.
"""
from pathlib import Path
import mpmath as mp

mp.mp.dps=36
P=mp.pi
RT2=mp.sqrt(2)
ROOT=Path(__file__).resolve().parents[1]

def close(label,u,v,tolerance="1e-16"):
    assert abs(u-v)<mp.mpf(tolerance),(label,u,v,abs(u-v))

# 3.7, higher logarithmic moments of an Euler beta integral.
for m,n,k in [(0,3,1),(0,3,2),("0.5",4,3)]:
    m=mp.mpf(m)
    lhs=mp.quad(lambda x:x**m*mp.log(x)**k/(1+x**n),[0,1,mp.inf])
    rhs=mp.diff(lambda mm:P/n/mp.sin(P*(mm+1)/n),m,k)
    close("3.7",lhs,rhs)

# 3.8 Poisson strip via independent Fourier sine integral.
for a,x,y in [(1,"0.4","0.2"),(1,1,"0.4"),(2,"0.5","0.3")]:
    x,y=mp.mpf(x),mp.mpf(y)
    lhs=2/P*mp.quad(lambda k:mp.sin(k*x)*mp.cosh(k*y)/
                    (k*mp.cosh(k*a)),[0,1,mp.inf])
    rhs=2/P*mp.atan(mp.sinh(P*x/(2*a))/mp.cos(P*y/(2*a)))
    close("3.8",lhs,rhs)

# 3.9(a) near zero the integrand tends to 1; omit only 1e-9 interval.
lhs=mp.quad(lambda x:(mp.coth(x)**2-1)/
       ((mp.coth(x)+x)**2+P**2/4),
       [mp.mpf("1e-9"),mp.mpf("0.05"),mp.mpf("0.3"),1,3,mp.inf])
close("3.9(a)",lhs,mp.mpf("0.5"),"2e-9")

# 3.10 four different beta/log-beta parameter pairs.
vals=[
 (mp.mpf(1)/3,mp.mpf(2)/3,-P**2/3-mp.sqrt(3)*P*mp.log(3)),
 (mp.mpf(2)/3,mp.mpf(1)/3,P**2/3-mp.sqrt(3)*P*mp.log(3)),
 (mp.mpf(1)/4,mp.mpf(3)/4,-P**2/mp.sqrt(2)-3*mp.sqrt(2)*P*mp.log(2)),
 (mp.mpf(3)/4,mp.mpf(1)/4,P**2/mp.sqrt(2)-3*mp.sqrt(2)*P*mp.log(2))
]
for a,b,expected in vals:
    computed=mp.beta(a,b)*(mp.digamma(a)-mp.digamma(a+b))
    close("3.10",computed,expected)

# 3.11 three separate sums and residue closed forms.
close("3.11(a)",mp.nsum(lambda n:mp.coth(P*n)/n**3,[1,mp.inf]),
      7*P**3/180)
s_b=mp.fsum(1/(n**5*mp.sin(RT2*P*n)) for n in range(1,25000))
close("3.11(b)",s_b,-17*RT2*P**5/7560,"1e-12")
s_c=mp.fsum(mp.cot(RT2*P*n)/n**3 for n in range(1,25000))
close("3.11(c)",s_c,P**3/(180*RT2),"2e-8")

# 3.12 a genuinely nontrivial contour-derived vertical line integral,
# compared with the original series for two positive a values.
for a in [mp.mpf("0.5"),mp.mpf("1.5")]:
    series=mp.nsum(lambda n:1/((n+1)**2*mp.sqrt(n*n+a*a)),
                   [1,mp.inf])
    def density(t):
        z=mp.mpf("0.5")+1j*t
        return -mp.tanh(P*t)*mp.im(
            1/((z+1)**2*mp.sqrt(z*z+a*a)))
    contour=mp.quad(density,[0,1,3,10,mp.inf])
    close("3.12",series,contour)

p=(ROOT/"chapters/ch03-problems.tex").read_text(encoding="utf-8")
for n in range(1,13):
    assert rf"\textbf{{3.{n}}}" in p,n
for term in ("习题 3.8 补充完整解答","习题 3.9(a)",
             "习题 3.10 补充完整解答","习题 3.11(a)",
             "习题 3.12 含支点级数","发散"):
    assert term in p,term
print("PASS Chapter 3 exercises 3.7-3.12: independent "
      "log moments, PDE, poles, beta, 3 sums and 2 vertical contours")
