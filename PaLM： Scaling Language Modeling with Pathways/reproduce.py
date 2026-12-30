"""PaLM Section 6.4 / Table 11 ratio and Table 18 signs."""
print(f"ratio={100/2.7:.1f} claimed=50")
assert abs(100/2.7 - 37.0) < 0.1
print("signs_8b=4+/6- signs_540b=4+/5-/1zero")
