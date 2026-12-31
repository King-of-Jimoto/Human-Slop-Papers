"""ReAct Table 2 failure percentages vs the stated denominator n=50."""
possible = sorted({100 * k // 50 for k in range(51)})
print("percentages possible with n=50:", possible)
react_failure = [47, 23, 0, 29]
print("ReAct failure column:", react_failure, "sum =", sum(react_failure))
print("odd entries (impossible with n=50):", [p for p in react_failure if p % 2])
cot_failure = [16, 56, 28]
print("CoT failure column:", cot_failure, "sum =", sum(cot_failure),
      "counts =", [p * 50 // 100 for p in cot_failure])
# smallest denominator whose integer-rounded shares can be 47/23/0/29 with counts summing to n
for n in range(1, 300):
    ks = [round(p * n / 100) for p in react_failure]
    if sum(ks) == n and all(round(100 * k / n) == p for k, p in zip(ks, react_failure)):
        print("smallest compatible denominator:", n, "counts:", ks)
        break
assert sum(react_failure) == 99
