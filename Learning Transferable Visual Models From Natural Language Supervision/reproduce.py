"""CLIP margins from printed tables."""
print(f"ucf101_margin={76.9-71.2:.1f} claimed=7.7")
print(f"ayahoo_error_reduction={(27.6-1.6)/27.6*100:.1f} claimed=95")
assert abs((76.9-71.2)-5.7) < 1e-9
