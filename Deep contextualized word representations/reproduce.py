"""ELMo Table 1 relative error reductions vs the 6-20% summary range."""
rows = [("SQuAD", 81.1, 85.8), ("SNLI", 88.0, 88.7), ("SRL", 81.4, 84.6),
        ("Coref", 67.2, 70.4), ("NER", 90.15, 92.22), ("SST-5", 51.4, 54.7)]
vals = []
for name, base, elmo in rows:
    rel = (elmo - base) / (100 - base) * 100
    vals.append(rel)
    print(f"{name} baseline={base} elmo={elmo} relative={rel:.2f}%")
print(f"range={min(vals):.2f}-{max(vals):.2f}% claimed=6-20%")
assert max(vals) > 20 and sum(v > 20 for v in vals) == 2
print("summary range 6-20% is inconsistent with Table 1 (5.8-24.9%)")
