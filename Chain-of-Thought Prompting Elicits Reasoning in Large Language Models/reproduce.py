"""Text/table mismatches in arXiv:2201.11903v6.

1. Section 3.2: PaLM 540B CoT "reaches within 2% of the state of the art" on
   AQuA and ASDiv. Table 1: AQuA prior best 37.9 vs PaLM 35.8 (gap 2.1 points);
   ASDiv prior best 75.3 vs PaLM 73.9 (gap 1.4 points, control).
2. Section 4 text: StrategyQA 75.6% vs prior best 69.4%. Table 4: PaLM 540B
   CoT StrategyQA is 77.8. Control: sports understanding 95.4 in both.
"""

aqua_gap = 37.9 - 35.8
asdiv_gap = 75.3 - 73.9
print(f"AQuA gap = 37.9 - 35.8 = {aqua_gap:.1f} points (claimed within 2)")
print(f"ASDiv gap = 75.3 - 73.9 = {asdiv_gap:.1f} points (control, within 2)")
assert aqua_gap > 2.0
assert asdiv_gap < 2.0

print("StrategyQA: text 75.6 vs Table 4 PaLM 540B CoT 77.8")
print("Sports control: text 95.4 vs Table 4 95.4")
assert abs(77.8 - 75.6) > 2.0
