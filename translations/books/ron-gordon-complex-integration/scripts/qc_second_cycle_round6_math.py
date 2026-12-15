#!/usr/bin/env python3
"""Second-cycle QC6, Ron Gordon Chapter 5, source PDF pp153–188.

Reproduce: python scripts/qc_second_cycle_round6_math.py
Numeric tests are samples, NOT a proof of every one of the 134 equations.
"""
import mpmath as m
m.mp.dps=38
pi=m.pi
checks=0
def check(label,actual,expected,tol="1e-25"):
    global checks
    err=abs(actual-expected)
    print(label, "absolute_error=", m.nstr(err,10))
    assert err<m.mpf(tol),(label,actual,expected)
    checks+=1

# (5.39): stable Cauchy convolution.
for a,b,x in [(1,2,.5),(.35,1.2,-1.7)]:
    a,b,x=map(lambda v:m.mpf(str(v)),(a,b,x))
    f=lambda t: (a/pi/(a*a+t*t))*(b/pi/(b*b+(x-t)**2))
    pts=[-m.inf,0,x,m.inf] if x>0 else [-m.inf,x,0,m.inf]
    check("(5.39)",m.quad(f,pts),(a+b)/pi/((a+b)**2+x*x))

# (5.48),(5.64): convolution by overlap AND sign-polynomial expression.
T=m.mpf("1.3")
def piece(t):
    if t<=0 or t>=3*T:return m.mpf(0)
    if t<=T:return T*t*t/2
    if t<=2*T:return T*T*t-T**3/2
    return 3*T**3/2+T*T*t-T*t*t/2
def sign_expr(t):
    return ((3*T**3+2*T*T*t-T*t*t)*m.sign(3*T-t)
        -(4*T**3-T*t*t)*m.sign(2*T-t)
        -(-T**3+2*T*T*t-T*t*t)*m.sign(T-t)
        +T*t*t*m.sign(t))/4
for q in ("-1",".2",".9","1.1","1.6","2.4","2.9","3.4"):
    t=m.mpf(q)*T;lo=max(m.mpf(0),t-T);hi=min(2*T,t)
    integral=T*m.quad(lambda u:u,[lo,hi]) if lo<hi else m.mpf(0)
    check("(5.48)",integral,piece(t))
    check("(5.64)",sign_expr(t),piece(t))

# (5.110)–(5.113): lattice sums with an EXPLICIT finite-tail bound.
for p,exact in [(4,2*pi/3),(5,115*pi/192),(6,11*pi/20)]:
    N=2400
    val=1+2*m.fsum((m.sin(m.mpf(k))/k)**p for k in range(1,N+1))
    # Symmetric omitted tail <= 2/(p-1)*N**(1-p).
    tail=2/(m.mpf(p-1)*N**(p-1))
    check("sinc lattice p="+str(p),val,exact,str(tail*2))

# (5.79): arctan-product integral.
for a,b in [(m.mpf("1"),m.mpf("1")),(m.mpf(".6"),m.mpf("2.1"))]:
    val=2*m.quad(lambda x:m.atan(a*x)*m.atan(b*x)/x**2,
                 [0,1,10,100,m.inf])
    check("(5.79)",val,pi*(a*m.log(1+b/a)+b*m.log(1+a/b)))

# (5.87): sinc on horizontal lines; truncated tail bounded rather
# than falsely claiming an infinite oscillatory integral exactly computed.
for y in [m.mpf(".2"),m.mpf("1.1")]:
    R=m.mpf(150)
    val=2*m.quad(lambda x:abs(m.sin(x+1j*y)/(x+1j*y))**2,
                 [0,1,10,50,R])
    expected=pi*m.sinh(2*y)/(2*y)
    deficit=expected-val
    bound=(m.cosh(2*y)+1)/R
    print("(5.87): truncation deficit",m.nstr(deficit,10),
          "rigorous tail bound",m.nstr(bound,10))
    assert 0<deficit<bound

# (5.119) shifted Poisson formula for a NON-EVEN Gaussian.
f=lambda t:m.exp(-m.mpf("1.3")*(t-m.mpf(".47"))**2)
x=m.mpf(".28")
F=lambda k:m.sqrt(pi/m.mpf("1.3"))*m.exp(-k*k/(4*m.mpf("1.3")))*m.exp(1j*k*m.mpf(".47"))
check("(5.119)",m.fsum(f(n+x) for n in range(-12,13)),
      m.fsum(m.exp(-2j*pi*k*x)*F(2*pi*k) for k in range(-12,13)))

# (5.118) exact erf path decomposition and (5.125) approximate
# Poisson-Gaussian series; absolute error reported, not uniform bound.
for sx,sy in [(".3",".6"),("1.2","1.4")]:
    x,y=m.mpf(sx),m.mpf(sy)
    exact=m.erf(x+1j*y)
    c=m.quad(lambda u:m.exp(u*u)*m.cos(2*x*u),[0,y])
    s=m.quad(lambda u:m.exp(u*u)*m.sin(2*x*u),[0,y])
    check("(5.118)",m.erf(x)+2*m.exp(-x*x)/m.sqrt(pi)*(s+1j*c),exact)
    fpart=lambda n:2*x*(1-m.cos(2*x*y)*m.cosh(n*y))+n*m.sin(2*x*y)*m.sinh(n*y)
    gpart=lambda n:2*x*m.sin(2*x*y)*m.cosh(n*y)+n*m.cos(2*x*y)*m.sinh(n*y)
    approx=m.erf(x)+m.exp(-x*x)/(2*pi*x)*(1-m.cos(2*x*y)+1j*m.sin(2*x*y))
    approx+=2*m.exp(-x*x)/pi*m.fsum(
        m.exp(-m.mpf(n)**2/4)/(n*n+4*x*x)*(fpart(n)+1j*gpart(n))
        for n in range(1,45))
    check("(5.125)",approx,exact,"5e-14")

# (5.128) a simple Laplace transform.
s=m.mpf("2.5")
check("(5.128)",m.quad(lambda t:t*m.exp(-(2+s)*t),[0,m.inf]),1/(s+2)**2)

# (5.115) p=7 lattice: compare with exact closed form using a proven
# positive bound on BOTH omitted tails, 2 / (6 N^6).
N=1400
s7=1+2*m.fsum((m.sin(m.mpf(n))/n)**7 for n in range(1,N+1))
closed7=5887*pi/11520+pi*(7-2*pi)**6/23040
check("(5.115)",s7,closed7,str(2/(6*m.mpf(N)**6)))

# (5.84) original s>1 integral against erfi(sqrt(x)).
# The x<=100 truncation at s=1.3 is numerical; tolerance 1e-14
# covers the exponentially decaying remainder.
for s in (m.mpf("1.3"),m.mpf("2"),m.mpf("3")):
    val=m.quad(lambda x:(m.sin(x)/x)*m.erfi(m.sqrt(x))*m.exp(-s*x),
               [0,1,4,15,50,100])
    R=m.sqrt((s-1)**2+1)
    exact=m.log((1+R+m.sqrt(2*R-2*(s-1)))/
                (1+R-m.sqrt(2*R-2*(s-1))))/2
    check("(5.84), s="+str(s),val,exact,"1e-14")

print("PASS:",checks,"independent numeric comparisons, plus two bounded-tail tests")
