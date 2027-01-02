"""ColBERT Table 4 space proportionality check."""
base = 286.0  # m=128, 4 bytes/dim, GiBs
for m, b, printed in [(128,2,143),(48,4,54),(24,2,27)]:
    pred = base * m/128 * b/4
    print(f"m={m} bytes={b} predicted={pred:.3f} printed={printed}")
print(f"m=48 at 2 bytes predicted={base*48/128*2/4:.3f}")
assert abs(base*48/128 - 107.25) < 1e-9
assert abs(base*128/128*2/4 - 143) < 1e-9
print("m=48 row is inconsistent by a factor of about 2")
