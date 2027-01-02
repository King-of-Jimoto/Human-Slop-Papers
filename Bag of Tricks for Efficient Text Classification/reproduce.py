"""fastText Section 3.1 bigram 1-4% claim vs Table 1."""
names = ["AG","Sogou","DBP","Yelp P.","Yelp F.","Yah. A.","Amz. F.","Amz. P."]
base = [91.5,93.9,98.1,93.8,60.4,72.0,55.8,91.2]
bigram = [92.5,96.8,98.6,95.7,63.9,72.3,60.2,94.6]
diffs = []
for n, a, b in zip(names, base, bigram):
    diffs.append(round(b-a, 1))
    print(f"{n} base={a} bigram={b} diff={b-a:+.1f}")
print(f"diff range={min(diffs):.1f} to {max(diffs):.1f} claimed=1 to 4")
assert min(diffs) < 1 and max(diffs) > 4
print("1-4% range is inconsistent with Table 1 at both ends")
