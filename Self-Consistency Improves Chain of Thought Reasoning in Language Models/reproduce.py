"""Self-Consistency Table 3 gain check."""
print(f"gain={49.5-42.9:.1f} claimed=6.8 max_with_rounding={49.55-42.85:.2f}")
assert 49.55-42.85 < 6.75
