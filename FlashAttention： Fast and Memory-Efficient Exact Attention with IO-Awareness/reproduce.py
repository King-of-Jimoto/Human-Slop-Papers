"""FlashAttention Sec.1 speedup claim vs Table 2."""
for size, megatron, flash, hf_ratio in (("small", 4.7, 2.7, 3.5), ("medium", 11.5, 6.9, 3.0)):
    ratio = megatron / flash
    print(f"GPT2-{size} megatron_speedup={ratio:.2f}x hf_speedup={hf_ratio:.1f}x claim=3x")
    assert ratio < 2.0 and hf_ratio >= 3.0
