"""DistilBERT Section 4 claims vs Tables 1-2."""
elmo = [44.1,68.6,76.6,71.1,86.2,53.4,91.5,70.4,56.3]
bert = [56.3,86.7,88.6,91.8,89.6,69.3,92.7,89.0,53.5]
distil = [51.3,82.2,87.5,89.2,88.5,59.9,91.3,86.9,56.3]
print(f"sst2 distil={distil[6]} elmo={elmo[6]} diff={distil[6]-elmo[6]:.1f}")
print(f"sts_b gap={distil[7]-elmo[7]:.1f} claimed=19")
for name, row, printed in [("elmo",elmo,68.7),("bert",bert,79.5),("distil",distil,77.0)]:
    print(f"{name} sum={sum(row):.1f} mean={sum(row)/9:.2f} printed={printed}")
print("squad prose F1=79.8 EM=70.4 table EM/F1=79.1/86.9")
assert distil[6] < elmo[6] and abs(distil[7]-elmo[7]-16.5) < 1e-9
assert abs(sum(bert)/9 - 79.72) < 0.01
print("section 4 claims are inconsistent with Table 1")
