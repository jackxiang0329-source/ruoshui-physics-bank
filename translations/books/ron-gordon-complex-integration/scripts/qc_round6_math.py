"""Round 6 (original PDF 153-188): reproducible high-precision spot checks.
Run: python3 scripts/qc_round6_math.py
Requires: mpmath. These tests do NOT establish full mathematical or PDF acceptance.
"""
import mpmath as mp
mp.mp.dps = 45

def near(label, got, expected, tol=mp.mpf("1e-38")):
    err = abs(got - expected)
    print(f"{label}: abs error = {mp.nstr(err, 7)}")
    assert err < tol, label

# (5.6), (5.76): complex conjugation is essential and present in printed original.
u = lambda x: (1+1j)*mp.exp(-x*x)
near("(5.6) Hermitian norm", mp.quad(lambda x: abs(u(x))**2,
    [-mp.inf, 0, mp.inf]), mp.sqrt(2*mp.pi))
wrong = mp.quad(lambda x: u(x)**2, [-mp.inf, 0, mp.inf])
assert abs(wrong - mp.sqrt(2*mp.pi)) > 1
f = lambda x: (1+1j)*mp.exp(-x*x)
g = lambda x: (1+2j)*mp.exp(-2*x*x)
F = lambda k: (1+1j)*mp.sqrt(mp.pi)*mp.exp(-k*k/4)
G = lambda k: (1+2j)*mp.sqrt(mp.pi/2)*mp.exp(-k*k/8)
near("(5.76) Parseval polarization",
    mp.quad(lambda x: f(x)*mp.conj(g(x)), [-mp.inf, 0, mp.inf]),
    mp.quad(lambda k: F(k)*mp.conj(G(k)), [-mp.inf, 0, mp.inf])/(2*mp.pi))

# (5.48): independent overlap integral at four non-boundary parameter pairs.
for T,t in [(.7,.3),(.7,1.1),(.7,1.8),(1.3,3.2)]:
    T,t = mp.mpf(str(T)),mp.mpf(str(t))
    lo,hi = max(0,t-T),min(2*T,t)
    direct = T*mp.quad(lambda v:v,[lo,hi]) if hi>lo else mp.mpf(0)
    piece = T*t*t/2 if t<T else (T*T*t-T**3/2 if t<2*T
            else (mp.mpf("1.5")*T**3+T*T*t-T*t*t/2 if t<3*T else 0))
    near(f"(5.48) T={T}, t={t}",direct,piece)

# (5.119): non-even shifted Gaussian distinguishes Fourier phase sign.
a,b,x=mp.mpf(10),mp.mpf(".37"),mp.mpf(".23")
h=lambda t:mp.exp(-a*(t-b)**2)
H=lambda k:mp.sqrt(mp.pi/a)*mp.exp(-k*k/(4*a))*mp.exp(1j*k*b)
lhs=sum(h(n+x) for n in range(-10,11))
rhs=sum(mp.exp(-2j*mp.pi*m*x)*H(2*mp.pi*m) for m in range(-10,11))
wrong=sum(mp.exp(2j*mp.pi*m*x)*H(2*mp.pi*m) for m in range(-10,11))
near("(5.119) correct phase",lhs,rhs)
assert abs(lhs-wrong)>mp.mpf(".5")

# (5.118): direct vertical-path quadrature for the complex error function.
for x,y in [(.4,.6),(1.3,1.7)]:
    x,y=mp.mpf(str(x)),mp.mpf(str(y))
    rhs=mp.erf(x)+2*mp.exp(-x*x)/mp.sqrt(mp.pi)*(
        mp.quad(lambda t:mp.exp(t*t)*mp.sin(2*x*t),[0,y])
        +1j*mp.quad(lambda t:mp.exp(t*t)*mp.cos(2*x*t),[0,y]))
    near(f"(5.118) x={x}, y={y}",rhs,mp.erf(x+1j*y))

# (5.114): exact integer check of the denominator, independently of OCR.
assert 47096*11520 == 5887*92160
print("Round 6 spot checks PASS; whole-book XeLaTeX and mathematical proof audit remain open.")
