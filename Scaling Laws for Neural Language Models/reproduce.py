"""Kaplan Eq. (6.7) coefficient/exponent vs the paper's own fits."""
PF = 8.64e19
coeff = 2 * PF / (6 * 1.3e9)
print(f"derived_coeff={coeff:.3g} derived_exp={1-0.73}")
for C in (1, 10000):
    derived = 2 * C * PF / (6 * 1.3e9 * C ** 0.73)
    printed = 4e10 * C ** 0.26
    print(f"C={C} derived={derived:.3g} printed_eq67={printed:.3g} ratio={printed/derived:.2f}")
assert abs(coeff - 2.22e10) / 2.22e10 < 0.01
