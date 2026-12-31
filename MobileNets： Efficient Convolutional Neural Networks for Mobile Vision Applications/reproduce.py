"""MobileNet Table 2 shares and Section 4.4 unit check."""
total = 568.740352  # M mult-adds, recomputed from Table 1 architecture
conv3x3 = 3 * 3 * 3 * 32 * 112 * 112 / 1e6
print(f"first 3x3 conv: {conv3x3:.3f}M mult-adds = {100 * conv3x3 / total:.2f}% (printed 1.19%)")
printed = [94.86, 3.06, 1.19, 0.18]
print("printed Mult-Adds column sum:", round(sum(printed), 2))
print("with 1.91 instead of 1.19:", round(sum(printed) - 1.19 + 1.91, 2))
print("parameters column (control) sum:", 74.59 + 1.06 + 0.02 + 24.33)
body = total - 1.024  # exclude FC
print(f"PlaNet MobileNet: body {body:.1f}M + final layer ~10M = {body + 10:.1f}M mult-adds")
print("printed as 0.58 Million; consistent unit is 0.58 Billion")
assert abs(100 * conv3x3 / total - 1.91) < 0.01
