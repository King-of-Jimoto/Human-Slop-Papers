"""Dropout Appendix A.1: printed momentum schedule vs text."""
p_i, p_f, T = 0.5, 0.99, 500
for t in (0, 250, 500):
    printed = (t / T) * p_i + (1 - t / T) * p_f
    corrected = (1 - t / T) * p_i + (t / T) * p_f
    print(f"t={t} printed={printed:.3f} corrected={corrected:.3f}")
assert (0 / T) * p_i + (1 - 0 / T) * p_f == 0.99  # starts at final value
assert (500 / T) * p_i + (1 - 500 / T) * p_f == 0.5  # ends at initial value
print("printed schedule decreases 0.99 -> 0.50; corrected increases 0.50 -> 0.99")
