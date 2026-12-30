"""Appendix A.5 lenience speedups exceed the Theorem 3.8 maximum.

Theorem 3.8: speedup(alpha, gamma, c) = (1 - alpha**(gamma+1)) / ((1-alpha)*(gamma*c+1)).
Appendix A.5 (arXiv:2211.17192v2) states c=0.015 and, for T5-small alpha values
0.62/0.71/0.76/0.84 (Table 5), improvement factors 2.5/3.1/3.6/5.
No choice of gamma reaches those factors; even alpha rounded up by 0.005 does not.
Control: the next paragraph (alpha 0.75/0.80/0.87, c=0.015, gamma=8) reproduces
the printed 3.3/3.9/4.9 exactly under the same formula.
"""

C = 0.015


def speedup(alpha: float, gamma: int, c: float = C) -> float:
    return (1 - alpha ** (gamma + 1)) / ((1 - alpha) * (gamma * c + 1))


def best(alpha: float) -> tuple[float, int]:
    return max((speedup(alpha, g), g) for g in range(1, 501))


for alpha, claimed in [(0.62, 2.5), (0.71, 3.1), (0.76, 3.6), (0.84, 5.0)]:
    value, gamma = best(alpha)
    upper, _ = best(alpha + 0.005)
    print(f"alpha={alpha:.2f} claimed={claimed:.1f} max={value:.3f} at gamma={gamma} "
          f"max(alpha+0.005)={upper:.3f}")
    assert value < claimed
    assert upper < claimed

for alpha, claimed in [(0.75, 3.3), (0.80, 3.9), (0.87, 4.9)]:
    value = speedup(alpha, 8)
    print(f"control alpha={alpha:.2f} gamma=8 speedup={value:.3f} printed={claimed:.1f}")
    assert abs(value - claimed) < 0.05
