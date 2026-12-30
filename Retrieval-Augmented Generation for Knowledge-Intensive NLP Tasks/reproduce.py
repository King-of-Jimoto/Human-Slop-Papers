"""RAG Table 4 column sums."""
spec=[16.8,37.4,11.8,6.9,20.1]
fact=[7.1,42.7,11.7,17.7,20.8]
print(f"specificity_sum={sum(spec):.1f} expected=100.0")
print(f"specificity_sum_with_v1_18.8={sum(spec)-11.8+18.8:.1f}")
print(f"control_factuality_sum={sum(fact):.1f}")
assert abs(sum(spec)-93.0)<1e-9 and abs(sum(fact)-100.0)<1e-9
