"""RoBERTa Table 7 RACE weighted average (middle share 0.29)."""
w=0.29
print(f"weighted_avg={w*86.5+(1-w)*81.3:.2f} printed=83.2")
assert abs(w*86.5+(1-w)*81.3-82.81) < 0.01
