"""BPE paper: 'rare and unseen words constitute 9-11%' double-counts OOVs.

Rare = not among the top 50,000 training types; OOV = not in the training
set at all, so every OOV is already rare. Table 2/3 counts:
EN->DE n=44085, rare=2900, OOV=1168; EN->RU n=55654, rare=5442, OOV=851.
"""
for pair, total, rare, oov in [("EN->DE", 44085, 2900, 1168), ("EN->RU", 55654, 5442, 851)]:
    correct = 100 * rare / total
    double_counted = 100 * (rare + oov) / total
    print(f"{pair}: rare={correct:.1f}% rare+OOV(double-counted)={double_counted:.1f}%")
    assert oov < rare  # OOV is a subset of rare by definition
assert round(100 * 2900 / 44085, 1) == 6.6
assert round(100 * 5442 / 55654, 1) == 9.8
