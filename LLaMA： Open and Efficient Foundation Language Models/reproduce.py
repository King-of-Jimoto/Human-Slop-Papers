"""LLaMA Sec.3.1 BoolQ exception vs Table 3."""
llama_boolq, chinchilla_boolq = 85.3, 83.7
print(f"BoolQ LLaMA-13B={llama_boolq} Chinchilla-70B={chinchilla_boolq} diff={llama_boolq-chinchilla_boolq:+.1f}")
assert llama_boolq > chinchilla_boolq
