#!/usr/bin/env python3
"""Ron Gordon pass 7: numerical tests of (5.147), (5.148), (5.190), (5.225),
(5.248), (5.258) and the distributional impulse in (5.226)."""
import mpmath as mp
mp.mp.dps = 45

def close(label, actual, expected, tol=mp.mpf('1e-32')):
    err = abs(actual-expected)
    assert err < tol, f'{label}: error={err}'
    print(f'{label}: abs_error={mp.nstr(err, 8)}')

tau = mp.mpf('1'); t = mp.mpf('0.7')
a = mp.mpf('1'); b = mp.mpf('1'); c = mp.mpf('1')
A = mp.mpf('1'); B = mp.mpf('.3')
for Rint in (5, 10, 20):
    R = mp.mpf(Rint)
    alpha = mp.asin(tau/R)
    theta0 = mp.pi/2-alpha
    theta1 = 3*mp.pi/2+alpha
    close(f'(5.147) upper endpoint R={Rint}',mp.re(R*mp.exp(1j*theta0)),tau)
    close(f'(5.147) lower endpoint R={Rint}',mp.re(R*mp.exp(1j*theta1)),tau)
    def integrand(theta):
        z = R*mp.exp(1j*theta)
        return 1j*z*(A*z+B)*mp.exp(t*z)/(a*z*z+b*z+c)
    arc = mp.quad(integrand,[theta0,mp.pi/2,mp.pi,3*mp.pi/2,theta1])
    den = abs(a)*R**2-abs(b)*R-abs(c)
    bound = R*(abs(A)*R+abs(B))/den*(mp.pi/(t*R)+2*alpha*mp.exp(t*tau))
    assert abs(arc) <= bound+mp.mpf('1e-35')
    print(f'(5.148) R={Rint}: |arc|={mp.nstr(abs(arc),12)}, rigorous_bound={mp.nstr(bound,12)}')

for a,b in [(mp.mpf('1'),mp.mpf('1')),(mp.mpf('.7'),mp.mpf('1.3'))]:
    I = mp.quad(lambda x: (x*(1-x))**(-mp.mpf('1.5'))*mp.exp(-a*a/x-b*b/(1-x)),[0,mp.mpf('.5'),1])
    closed = mp.sqrt(mp.pi)*(1/a+1/b)*mp.exp(-(a+b)**2)
    close(f'(5.190) a={a} b={b}',I,closed)

for tval in (mp.mpf('1.2'),mp.mpf('2'),mp.mpf('3')):
    I = mp.quad(lambda x: mp.sin(mp.sqrt(x*(1-x)))*mp.exp(-tval*x),[0,1])
    closed = mp.pi/2*mp.exp(-tval/2)*mp.besseli(1,mp.sqrt(tval*tval-1)/2)/mp.sqrt(tval*tval-1)
    close(f'(5.225) t={tval}',I,closed)

for s in (mp.mpf('-.5'),mp.mpf('-1.5')):
    if s > -1:
        lhs = mp.quad(lambda u: 2*u**(2*s-1)*mp.log1p(u*u),[0,1]) + mp.quad(lambda u: 2*u**(-1-2*s)*mp.log1p(1/(u*u)),[0,1])
        rhs = mp.pi/(s*mp.sin(mp.pi*s))
        close(f'(5.248) s={s}',lhs,rhs)
    lhs2 = mp.quad(lambda u: 2*u**(2*s-1)*mp.log1p(u*u)**2,[0,1]) + mp.quad(lambda u: 2*u**(-1-2*s)*mp.log1p(1/(u*u))**2,[0,1])
    rhs2 = -2*mp.pi*(mp.digamma(-s)+mp.euler)/(s*mp.sin(mp.pi*s))
    close(f'(5.258) s={s}',lhs2,rhs2)

for s in (mp.mpf('10'),mp.mpf('100'),mp.mpf('1000')):
    mass = mp.exp(s-mp.sqrt(s*s+s))
    print(f'(5.226) impulse mass estimate s={s}: {mp.nstr(mass,16)}')
print('QC7 math checks passed.')
