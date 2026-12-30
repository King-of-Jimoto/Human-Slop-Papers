"""Constitutional AI: 90% claim vs Figure 11; scale endpoints."""
import math
need=math.floor(0.90*221)+1
print(f"over_90pct_of_221_needs_at_least={need} ({need/221*100:.2f}%) figure_max~0.87")
print("harm_scale_appendix_b=1-5 section_4.5=0-4")
print(f"control={221+217} hhh_total_claimed=438")
assert need==199 and 221+217==438
