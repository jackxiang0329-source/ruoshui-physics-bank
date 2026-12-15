#!/usr/bin/env python3
"""Second QC cycle, batch4: Chapter3 pp92-118 and divergent Exercise 3.9(b)."""
import mpmath as m
m.mp.dps=45
def check(name,v,ex,tol="1e-20"):
    error=abs(v-ex)
    print(name,m.nstr(error,8))
    assert error<m.mpf(tol),name
for a,b,c in [(".23",".51","1.6"),(".42",".21","1.3"),(".6",".16","1.1")]:
    a,b,c=map(m.mpf,(a,b,c))
    v=2*m.quad(lambda x:m.sinh(a*x)*m.sinh(b*x)/m.cosh(c*x),[0,1,10,60,200])
    rhs=m.pi/(2*c)*(m.sec(m.pi*(a+b)/(2*c))-m.sec(m.pi*(a-b)/(2*c)))
    check("(3.149)",v,rhs,"1e-28")
for op,ex in ((m.cos,(2+m.sqrt(2)-m.sqrt(6))/8),(m.sin,(m.sqrt(2)+m.sqrt(6)-2*m.sqrt(3))/8)):
    v=m.quad(lambda x:op(m.pi*x*x)/(1+2*m.cosh(2*m.pi*x/m.sqrt(3))),[0,1,3,10,30])
    check("(3.166)/(3.167)",v,ex)
check("(3.175)",m.beta(m.mpf("2.5"),m.mpf(".5")),3*m.pi/8)
check("(3.185)",m.quad(lambda x:m.log(x)/m.sqrt(x*(1-x)),[0,m.mpf(".5"),1]),-2*m.pi*m.log(2))
check("(3.213)",m.nsum(lambda k:(-1)**(k+1)/(k**3*m.sinh(m.pi*k)),[1,m.inf]),m.pi**3/360)
target=-13*m.pi**3/(360*m.sqrt(2))
for N in (30,100,300,1000):
    val=m.fsum([1/(m.mpf(k)**3*m.sin(m.sqrt(2)*m.pi*k)) for k in range(1,N+1)])
    print("(3.224)",N,"error",m.nstr(val-target,8))
assert abs(val-target)<m.mpf("1e-6")
f=lambda x:m.cosh(m.pi*x)*m.cos(m.pi*x*x)/m.sinh(m.pi*x)**2
for e in map(m.mpf,(".1",".05",".02",".01")):
    I=m.quad(f,[e,.5,1,3,10,25])
    print("Original Exercise 3.9(b): cutoff*integral",str(e),m.nstr(e*I,12))
assert abs(m.mpf(".01")*m.quad(f,[m.mpf(".01"),.5,1,3,10,25])-1/m.pi**2)<m.mpf(".002")
print("PASS: all mathematical samples; exercise 3.9(b) is divergent as printed.")
