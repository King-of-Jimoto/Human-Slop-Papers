"""U-Net Eq. (1): printed energy vs corrected cross-entropy."""
import math
for p in (0.9, 0.1):
    print(f"p={p} printed_E={math.log(p):.4f} corrected_E={-math.log(p):.4f}")
assert math.log(0.1) < math.log(0.9)  # minimizing printed E prefers the worse prediction
assert -math.log(0.9) < -math.log(0.1)
print("printed E is minimized by the worse prediction; corrected E by the better one")
