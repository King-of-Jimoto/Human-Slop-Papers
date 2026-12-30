"""ZeRO Table 4: hidden size 4096 cannot give 40B/60B models; 6144 does."""
# Transformer parameters are dominated by ~12*L*H^2 (attention 4H^2 + MLP 8H^2 per layer).
for label, layers, hidden in [
    ("40B printed H=4096", 88, 4096),
    ("60B printed H=4096", 132, 4096),
    ("40B corrected H=6144", 88, 6144),
    ("60B corrected H=6144", 132, 6144),
]:
    params_b = 12 * layers * hidden * hidden / 1e9
    print(f"{label}: 12*L*H^2 = {params_b:.1f}B")
assert abs(12 * 88 * 6144**2 / 1e9 - 40) < 1
assert abs(12 * 132 * 6144**2 / 1e9 - 60) < 1
assert 12 * 132 * 4096**2 / 1e9 < 30  # even the 60B row stays under 30B as printed
