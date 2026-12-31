"""ALBERT parameter counts vs the printed 235M / 233M / 225M."""
def params(H, E=128, V=30000):
    return V * E + E * H + 512 * H + (12 * H * H + 13 * H) + (H * H + H)
for H, printed in [(768, "12M"), (1024, "18M"), (2048, "60M"), (4096, "225M (Table 12)"), (6144, "499M")]:
    print(f"H={H}: computed {params(H) / 1e6:.2f}M, printed {printed}")
print(f"H=4096 xxlarge: computed {params(4096) / 1e6:.2f}M vs Table 1/2 235M, Section 3.2 text 233M")
print(f"225/334 = {225 / 334:.3f} (about 67%), 233/334 = {233 / 334:.3f}")
assert abs(params(4096) / 1e6 - 224.62) < 0.01
