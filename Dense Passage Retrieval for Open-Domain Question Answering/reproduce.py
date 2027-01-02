"""DPR abstract 9-19% claim vs Table 2 top-20 gaps."""
bm25 = {"NQ":59.1, "TriviaQA":66.9, "WQ":55.0, "TREC":70.9, "SQuAD":68.8}
dpr = {"NQ":78.4, "TriviaQA":79.4, "WQ":73.2, "TREC":79.8, "SQuAD":63.2}
for k in bm25:
    print(f"{k} bm25={bm25[k]} dpr_single={dpr[k]} gap={dpr[k]-bm25[k]:+.1f}")
gaps = [dpr[k]-bm25[k] for k in bm25]
print(f"gap range={min(gaps):+.1f} to {max(gaps):+.1f} claimed=9 to 19")
assert dpr["SQuAD"] < bm25["SQuAD"]
print("9-19% range excludes SQuAD, which the abstract does not state")
