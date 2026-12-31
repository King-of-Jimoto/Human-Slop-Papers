"""BART Table 6 vs abstract/Section 1 BLEU improvement."""
from decimal import Decimal, ROUND_HALF_UP

baseline = Decimal("36.80")
tuned = Decimal("37.96")
diff = tuned - baseline
print(f"Table 6: {tuned} - {baseline} = {diff}")
print(f"one decimal (round half up): {diff.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)}")
print("stated in abstract/Section 1: 1.1")
# rounding interval for the true difference
lo = (tuned - Decimal("0.005")) - (baseline + Decimal("0.005"))
hi = (tuned + Decimal("0.005")) - (baseline - Decimal("0.005"))
print(f"true difference in [{lo}, {hi}] if table values are rounded to 2dp")
# control: ELI5 ROUGE-L improvement in Section 5.3 / Table 5
print(f"control ELI5: 24.3 - 23.1 = {Decimal('24.3') - Decimal('23.1')} (stated 1.2)")
assert diff == Decimal("1.16")
assert lo >= Decimal("1.15")
