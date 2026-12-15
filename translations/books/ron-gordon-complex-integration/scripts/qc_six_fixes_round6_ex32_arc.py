#!/usr/bin/env python3
"""QC6 original Exercise 3.2: pole-avoiding semicircle and residues.

The mathematical proof in ch03-problems.tex uses dominated convergence
along even radii R=2N, which avoid the tanh poles i(2k+1).
Five high-precision integral identities are independent numerical checks.
"""
from pathlib import Path
import mpmath as mp

mp.mp.dps = 65
previous = mp.inf
for radius in (4, 8, 16, 32, 64):
    N = radius // 2

    def arc_integrand(theta):
        z = radius * mp.exp(1j * theta)
        return 1j * z * z/(z*z + 1) * mp.tanh(mp.pi*z/2)

    # The second half of the arc is the conjugate of the first half
    # after reversing theta, so the whole arc is twice the real part.
    half_arc = mp.quad(
        arc_integrand,
        [0, mp.pi/2-mp.mpf(".3"),
         mp.pi/2-mp.mpf(".03"),
         mp.pi/2-mp.mpf(".002"), mp.pi/2],
    )
    arc = 2*mp.re(half_arc)
    real_axis = 2*mp.quad(
        lambda x: x/(x*x+1) * mp.tanh(mp.pi*x/2),
        [0, 1, radius],
    )
    # Formulae (3.42)-(3.46) give precisely the finite-radius sum.
    residue_sum = (
        2*mp.fsum(mp.mpf(1)/k for k in range(1, N))
        + mp.mpf(1)/N
    )
    assert abs(real_axis + arc - residue_sum) < mp.mpf("1e-56"), (
        radius, real_axis + arc - residue_sum
    )
    assert abs(arc) < previous
    previous = abs(arc)
    print(
        "R", radius,
        "arc", mp.nstr(arc, 22),
        "residue_error", mp.nstr(real_axis+arc-residue_sum, 4),
    )

# For R=2N>=4, tanh is uniformly bounded on the arc:
# if |Re z|>=1 use |tanh(pi z/2)|<=coth(pi/2);
# if |Re z|<1 then 0<=R-Im z<=1/R<=1/4,
# so |cos(pi Im z/2)|>=cos(pi/8)>0.
# The remaining rational factor has modulus <=16/15.
assert mp.coth(mp.pi/2) < 2
assert mp.cos(mp.pi/8) > mp.mpf(".9")
assert previous < mp.mpf(".0005")

root = Path(__file__).resolve().parents[1]
chapter = root/"chapters/ch03-problems.tex"
if chapter.exists():
    text = chapter.read_text(encoding="utf-8")
    start = text.index(r"\textbf{习题 3.2 完整围道估计")
    end = text.index(r"\medskip\noindent\textbf{3.3}", start)
    proof = text[start:end]
    for required in (
        r"R=2N\ge4",
        r"\coth(\pi/2)",
        r"\cos(\pi/8)",
        r"\frac{16}{15}",
        r"\operatorname{sgn}(\cos\theta)",
        r"\lim_{N\to\infty}A_{2N}",
        r"2H_{N-1}+\frac1N",
        "支配收敛定理",
        "非原书内容",
    ):
        assert required in proof, required

print("PASS QC6: Exercise 3.2 arc vanishes and all five residue identities hold")
