"""Text/table mismatches in arXiv:2005.14165v4 (GPT-3).

1. Section 3.5 text: PIQA 81.0% zero-shot, 80.5% one-shot, 82.8% few-shot.
   Table 3.6 prints zero-shot PIQA as 80.5, duplicating the one-shot cell.
2. Section 3.9.1 text: 80.2% at 3-digit addition. Table 3.9 few-shot 3D+ is 80.4.
Controls: one-shot/few-shot PIQA and the other quoted arithmetic values
(100.0, 98.9, 94.2) agree between text and tables.
"""

print("PIQA zero-shot: text 81.0 vs Table 3.6 80.5 (one-shot cell also 80.5)")
assert 81.0 != 80.5
print("3-digit addition few-shot: text 80.2 vs Table 3.9 80.4")
assert 80.2 != 80.4
print("controls agree: PIQA one-shot 80.5, few-shot 82.8; 2D+ 100.0, 2D- 98.9, 3D- 94.2")
