#!/usr/bin/env python3
"""Original PDF pp233-255, chapter 6 conclusion and epilogue.

Independent high-precision maths + actual source continuity. CI success does
not itself certify full-book typesetting, illustration layout or publishing.
"""
from pathlib import Path
import re
import mpmath as mp

mp.mp.dps=50
PI=mp.pi
ROOT=Path(__file__).resolve().parents[1]
passed=0
def close(name,a,b,tol="1e-30"):
    global passed
    assert abs(a-b)<mp.mpf(tol),(name,a,b,a-b)
    passed+=1

# (6.54) finite Watson expansion: first N terms cannot imply all orders.
alpha=mp.mpf(".25")
beta=mp.mpf(".5")
f=lambda t:t**alpha*(1-2*t**beta+3*t**(2*beta)/(1+t))
for x in map(mp.mpf,(30,80,200)):
    actual=mp.quad(lambda t:f(t)*mp.exp(-x*t),[0,1,mp.inf])
    finite=mp.gamma(alpha+1)*x**(-alpha-1)-2*mp.gamma(alpha+beta+1)*x**(-alpha-beta-1)
    scaled=(actual-finite)*x**(alpha+2*beta+1)
    assert 0<scaled<3*mp.gamma(alpha+2*beta+1)
    assert abs(scaled-3*mp.gamma(alpha+2*beta+1))<mp.mpf(".25")
    passed+=1

# (6.60-62): accurate first two Stieltjes h-transform residues.
for x in map(mp.mpf,(100,500,2000)):
    v=mp.exp(1/x)*mp.e1(1/x)/x
    a=(mp.log(x)-mp.euler)/x
    b=(mp.log(x)+1-mp.euler)/x**2
    assert abs((v-a-b)*x**3)<2*(mp.log(x)+5)
    passed+=1

# (6.71, 6.74) two Mellin-transform kernel asymptotics.
for R in map(mp.mpf,(200,2000,10000)):
    I1=mp.quad(lambda t:1/mp.sqrt(1+R*t*t),[0,1/mp.sqrt(R),1])
    close("6.71",I1,mp.asinh(mp.sqrt(R))/mp.sqrt(R))
    I2=mp.quad(lambda t:mp.log(t)/mp.sqrt(1+R*t*t),[0,1/mp.sqrt(R),1])
    L=mp.log(R)
    asym=-(L*L/8+mp.log(2)*L/2+(PI**2+6*mp.log(2)**2)/12)/mp.sqrt(R)
    assert abs(I2-asym)<(L*L+5)/R**mp.mpf("1.5")
    passed+=1

# (6.76) beta second derivative, (6.97) classical Euler integral.
v=2*mp.quad(lambda t:mp.log(mp.sin(t)**2)**2,[0,PI/4,PI/2])
close("6.76",v,PI**3/3+4*PI*mp.log(2)**2)
close("6.97",mp.quad(lambda t:mp.log(t)*mp.log1p(-t),[0,mp.mpf(".5"),1]),
      2-PI**2/6)

# (6.84--89) independently integrate all three finite-interval kernels.
for R in map(mp.mpf,(500,5000,50000)):
    L=mp.log(R)
    H0=((1+R)*mp.log1p(R)-R)/R
    H1=mp.quad(lambda t:mp.log(t)*mp.log1p(R*t),[0,1/R,1])
    H2=((R+1)*(mp.log1p(R)**2-2*mp.log1p(R)+2)-2)/R
    a0=L-1+(L+1)/R
    a1=-L+2-(L**2/2+L+PI**2/6+1)/R
    a2=L**2-2*L+2+(L**2-2)/R
    assert abs((H0-a0)*R**2)<2
    assert abs((H1-a1)*R**2)<1
    assert abs((H2-a2)*R**2)<L+2
    passed+=3

# (6.100) cubic Euler-Maclaurin exactly; no asymptotic remainder.
for M,N in ((1,8),(2,17)):
    actual=sum(k**3 for k in range(M,N+1))
    rhs=mp.quad(lambda x:x**3,[M,N])+(M**3+N**3)/2
    rhs+=mp.mpf(1)/12*(3*N**2-3*M**2)
    close("6.100",actual,rhs)

# (6.102), (6.107) alternating and plain series independently.
for a in map(mp.mpf,("1.5","3","8")):
    plain=mp.nsum(lambda n:1/(n*n+a*a),[1,mp.inf])
    close("6.102",plain,PI/(2*a)*mp.coth(PI*a)-1/(2*a*a))
    alt=mp.nsum(lambda n:(-1)**(n+1)/(n*n+a*a),[1,mp.inf])
    close("6.107",alt,1/(2*a*a)-PI/(2*a)*mp.csch(PI*a))

# (6.117) Raabe integral; (6.119) finite n with explicit remainder.
close("6.117",mp.quad(mp.loggamma,[0,mp.mpf(".1"),1]),mp.log(2*PI)/2)
for n in (2,5,9):
    total=mp.fsum(mp.loggamma(k+1) for k in range(1,n+1))
    integral=mp.quad(mp.loggamma,[0,1,n+1])
    r1=total-integral-mp.loggamma(n+1)/2
    rhs=((n+1)*mp.log(2*PI)/2-n*(n+1)/2+
         (n+mp.mpf("1.5"))*mp.loggamma(n+1)+r1)/2
    close("6.119",total,rhs)

# (6.129) Stieltjes constant sign, Euler alternating series.
ell=mp.log(2)
expected=ell**3/3-mp.euler*ell**2-2*mp.stieltjes(1)*ell
direct=mp.nsum(lambda n:(-1)**(n+1)*mp.log(n)**2/n,
               [1,mp.inf],method="alternating")
close("6.129",direct,expected)

# Epilogue exact factorization and LOGARITHMIC DERIVATIVE identity.
def multiply(a,b):
    ret=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            ret[i+j]+=x*y
    return ret
qp=[1,4,10,4,1];qm=[1,-4,10,-4,1]
assert multiply(qp,qm)==[1,0,4,0,70,0,4,0,1]
dqp=[4,20,12,4] # Q_+'(z), ascending powers;dqm=[-4,20,-12,4] # Q_-'(z), ascending powers
difference=[x-y for x,y in zip(multiply(dqm,qp),multiply(dqp,qm))]
assert difference==[-8,0,56,0,-56,0,8,0] # product has 8 slots, degree 6
passed+=2
phi=(1+mp.sqrt(5))/2
theta=mp.atan(mp.sqrt(phi))
for radius in (phi+mp.sqrt(phi),phi-mp.sqrt(phi)):
    for sign in (1,-1):
        for direction in (1,-1):
            z=sign*radius*mp.exp(1j*direction*theta)
            q=mp.polyval([1,0,4,0,70,0,4,0,1],z)
            assert abs(q)<mp.mpf("1e-44")
            der=8*z**7+24*z**5+280*z**3+8*z
            res=8*(z*z-1)*(z**4-6*z*z+1)/der
            close("epilogue residue",res,1 if mp.re(z)>0 else -1)
            passed+=1
K=lambda x:8*(x*x-1)*(x**4-6*x*x+1)/(x**8+4*x**6+70*x**4+4*x*x+1)
close("epilogue no log",mp.quad(K,[0,mp.mpf(".25"),1,4,mp.inf]),0)
value=mp.quad(lambda x:K(x)*mp.log(x),[0,.1,.5,1,2,10,mp.inf])
close("epilogue final",value,4*PI*mp.acot(mp.sqrt(phi)))

# Source covers 6.45--6.129 with ORIGINAL unique numbers.
names=[
 "ch06-02-htransform-intro.tex",
 "ch06-03-htransform-evaluation.tex",
 "ch06-04-classic-integral.tex",
 "ch06-05-euler-maclaurin-a.tex",
 "ch06-06-euler-maclaurin-b.tex",
 "epilogue.tex",
]
sources=[(ROOT/"chapters"/file).read_text("utf-8") for file in names]
merged="\n".join(sources)
for k in range(45,130):
    tag=rf"\tag{{6.{k}}}\label{{eq:6.{k}}}"
    assert merged.count(tag)==1,(k,merged.count(tag))
for name,src in zip(names,sources):
    stack=[]
    for mode,env in re.findall(r"\\(begin|end)\{([^}]+)\}",src):
        if mode=="begin": stack.append(env)
        else: assert stack and stack.pop()==env,(name,env)
    assert not stack,(name,stack)
assert r"\sum_{n=0}^{N-1}" in sources[0] and r"O\!\left(x^{-\alpha-\beta N-1}\right)" in sources[0]
assert "适用范围：" in sources[0] and "前 $N$ 项" in sources[0]
assert all(token not in sources[0] for token in ("旧中文稿", "本轮", "旧译稿"))
assert "0<\operatorname{Re}z<1" in sources[1]
assert r"\frac{Q_-'(z)}{Q_-(z)}" in sources[5]
assert r"\boxed{4\pi\operatorname{arccot}\sqrt\varphi}" in sources[5]
for figure in ("ch06-stieltjes-h.tex","ch06-dogbone.tex"):
    assert (ROOT/"figures"/figure).is_file(),figure
dogbone=(ROOT/"figures/ch06-dogbone.tex").read_text("utf-8")
# A single continuous main stroke must connect the outer arcs, slit banks,
# and both origin/one indentations: no detached full-circle outline.
assert dogbone.count(r"\draw[very thick]")==1
assert r"arc[start angle=0,end angle=180,radius=\R]" in dogbone
assert r"arc[start angle=180,end angle=360,radius=\R]" in dogbone
assert "arc[start angle=0,end angle=360" not in dogbone
assert "150.945396" in dogbone and ".205912603" in dogbone
print("PASS original PDF233-255: ",passed,
      "independent arithmetic assertions, 85 formulas, 2 figures, epilogue")
