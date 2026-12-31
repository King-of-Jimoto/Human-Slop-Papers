"""EfficientNet Table 5 ratios and geo-mean."""
import math
print(f"pets 58/17={58/17:.4f} printed=5.6 max_with_rounding={58.5/16.5:.4f}")
printed = [21, 21, 1.5, 4.1, 1.5, 4.1, 5.6, 2.4]
geomean = lambda xs: math.exp(sum(math.log(x) for x in xs) / len(xs))
print(f"geomean_printed_ratios={geomean(printed):.4f}")
corrected = [85/4, 85/4, 41/28, 41/10, 41/28, 41/10, 58/17, 41/17]
print(f"geomean_from_printed_params={geomean(corrected):.4f}")
print(f"control food101 41/17={41/17:.4f} printed=2.4")
print(f"pnasnet flops 23/4.2={23/4.2:.4f} printed=6.0 max_with_rounding={23.5/4.15:.4f}")
assert 58.5 / 16.5 < 5.6 and 23.5 / 4.15 < 5.95
