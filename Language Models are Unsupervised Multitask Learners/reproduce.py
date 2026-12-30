"""GPT-2 Table 2 parameter counts vs the stated architecture.

Vocab 50257, context 1024 (tied embeddings). Per layer: attention 4d^2+4d,
MLP 8d^2+5d, two LayerNorms 4d. Table 2 prints 117M/345M/762M/1542M;
the authors' README later acknowledged the counts were wrong.
"""
for layers, d, printed in [(12, 768, 117), (24, 1024, 345), (36, 1280, 762), (48, 1600, 1542)]:
    total = (50257 + 1024) * d + layers * (12 * d * d + 13 * d) + 2 * d
    print(f"L={layers} d={d}: computed={total / 1e6:.1f}M printed={printed}M")
    assert total / 1e6 > printed + 5
