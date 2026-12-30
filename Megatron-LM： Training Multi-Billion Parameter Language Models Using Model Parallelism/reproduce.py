"""Megatron-LM Table 5 RACE weighted-mean check."""
w_albert = (88.9-88.6)/(91.2-88.6)
w_megatron = (90.9-90.0)/(93.1-90.0)
print(f"implied_middle_weight albert={w_albert:.3f} megatron={w_megatron:.3f}")
print(f"corrected_total={0.29*91.2+0.71*88.6:.1f}")
assert w_albert < 0.15 < w_megatron
