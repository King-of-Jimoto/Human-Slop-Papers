"""BERT Appendix A.2: epoch count vs sequence-length schedule."""
full = 256 * 512 * 10**6
mixed = int((0.9 * 256 * 128 + 0.1 * 256 * 512) * 10**6)
print(f"all-512 tokens={full} epochs={full / 3.3e9:.1f}")
print(f"90/10 tokens={mixed} epochs={mixed / 3.3e9:.1f}")
assert abs(full / 3.3e9 - 39.7) < 0.1
assert abs(mixed / 3.3e9 - 12.9) < 0.1
print("about-40-epochs holds only if every step used length 512")
