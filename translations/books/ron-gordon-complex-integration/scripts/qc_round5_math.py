"""Independent high-precision checks, Chapter 4 (original PDF pages 119-152)."""
import mpmath as mp
mp.mp.dps = 50
P = mp.pi

def integrate(fun):
    return mp.quad(fun, [0, mp.mpf('.2'), mp.mpf('.8'), 1, mp.mpf('1.2'), 2, 8, mp.inf])

def check(label, actual, expected, tol=mp.mpf('1e-35')):
    err = abs(actual-expected)
    print(label, "value", mp.nstr(actual, 22), "error", mp.nstr(err, 8))
    assert err < tol, label

check('(4.26)', integrate(lambda x: mp.mpf('.5') if x == 1 else mp.log(x)/(x*x-1)), P**2/4)
check('(4.47)', integrate(lambda x: mp.mpf('.25') if x == 1 else (mp.log(x)/(x*x-1))**2), P**2/4)
check('(4.73)', integrate(lambda x: mp.log(2)/2 if x == 1 else mp.log(x)*mp.log(1+x)/(x*x-1)), 7*mp.zeta(3)/8+P**2*mp.log(2)/4)
check('(4.88)', mp.quad(lambda x:x/(1+mp.exp(x)), [0,1,4,12,mp.inf]), P**2/12)
for m in (1,2,3):
    val = mp.quad(lambda x: mp.sin(x)/mp.sinh(x)*mp.exp(-2*m*x) if x else 1, [0,1,4,12,mp.inf])
    closed = P/2*mp.tanh(P/2)-sum(1/mp.mpf(2*k*k+2*k+1) for k in range(m))
    check(f'(4.106) m={m}', val, closed)
for a,w in [(mp.mpf('1.2'),mp.mpf('.3')),(mp.mpf('1.2'),mp.mpf('1')),(mp.mpf('1.2'),mp.mpf('2'))]:
    # Singular numerator subtraction; PV integral 1/(x^2-w^2) from 0 to infinity is zero.
    g = lambda x: (mp.exp(-a*x*x)-mp.exp(-a*w*w))/(x*x-w*w) if x != w else -a*mp.exp(-a*w*w)
    actual = mp.quad(g,[0,w/2,w,2*w,8,mp.inf])
    expected = -P/(2*w)*mp.exp(-a*w*w)*mp.erfi(mp.sqrt(a)*w)
    check(f'(4.133) PV a={a} w={w}', actual, expected)

# The clockwise arc gamma_10 has phi=2*pi -> pi. The limit equals +2*pi^3*i*log(2).
for e in (mp.mpf('.01'), mp.mpf('.001')):
    f = lambda t: 1j*e*mp.exp(1j*t)*(mp.log(1+e*mp.exp(1j*t))+2j*P)**2*mp.log(2+e*mp.exp(1j*t))/((1+e*mp.exp(1j*t))**2-1)
    actual = mp.quad(f,[2*P,P])
    target = 2j*P**3*mp.log(2)
    print('(4.60)->(4.71)', 'eps',e,'value',mp.nstr(actual,20),'limit',mp.nstr(target,20))
    assert abs(actual-target) < 100*e
print('ALL SELECTED CHECKS PASS')
