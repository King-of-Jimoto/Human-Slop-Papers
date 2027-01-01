"""GPT-1 Section 1 absolute improvements vs the paper's own scores."""
items = [("StoryCloze", 86.5, 77.6, 8.9), ("RACE", 59.0, 53.3, 5.7),
         ("MultiNLI", 82.1, 80.6, 1.5), ("GLUE", 72.8, 68.9, 5.5)]
for name, ours, prev, claimed in items:
    print(f"{name} ours={ours} prev={prev} diff={ours-prev:.1f} claimed={claimed}")
print(f"GLUE relative={(72.8-68.9)/68.9*100:.2f}%")
assert abs((72.8 - 68.9) - 3.9) < 1e-9
print("GLUE absolute improvement is 3.9 points, not 5.5")
