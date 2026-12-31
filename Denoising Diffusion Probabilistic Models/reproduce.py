"""DDPM Section 4.4 interpolation indices vs the beta schedule."""
import math

betas = [1e-4 + (0.02 - 1e-4) * i / 999 for i in range(1000)]
for t in (500, 1000):
    abar = math.prod(1 - b for b in betas[:t])
    print(f"t={t}: abar={abar:.8g} sqrt(abar)={math.sqrt(abar):.8g} 1-abar={1 - abar:.8g}")
abar500 = math.prod(1 - b for b in betas[:500])
print("printed formula at t=500, lambda=0.5, x0=1, x0'=-1: 0.0 (deterministic)")
print(f"latent interpolation variance (shared noise): {1 - abar500:.8g}")
abar1000 = math.prod(1 - b for b in betas)
print(f"source coefficient at t=1000: printed 1.0 vs latent {math.sqrt(abar1000):.8g} "
      f"(ratio {1 / math.sqrt(abar1000):.1f}x)")
assert abs(abar500 - 0.07858724) < 1e-7
