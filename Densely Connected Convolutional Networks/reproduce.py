"""DenseNet Table 1 layer counts."""
models = {
    "DenseNet-121": (6, 12, 24, 16),
    "DenseNet-169": (6, 12, 32, 32),
    "DenseNet-201": (6, 12, 48, 32),
    "DenseNet-264": (6, 12, 64, 48),
}
for name, repeats in models.items():
    total = 1 + 2 * sum(repeats) + 3 + 1
    printed = int(name.split("-")[1])
    print(f"{name} repeats={repeats} counted={total} printed={printed} match={total == printed}")
    assert total % 2 == 1
assert 1 + 2 * 130 + 3 + 1 == 265
