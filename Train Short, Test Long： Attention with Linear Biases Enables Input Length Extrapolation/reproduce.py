"""ALiBi: text/caption speed claims vs Appendix Table 1."""
sin_train = {512: 28.5, 1024: 26.0, 3072: 15.3}
alibi_train = {512: 28.3, 1024: 25.8, 3072: 15.5}
sin_eval = {512: 82.1, 1024: 77.8, 3072: 42.4}
alibi_eval = {512: 85.8, 1024: 76.4, 3072: 42.2}
print(f"text L=1024 sinusoidal 28.5k; Table 1 L=1024={sin_train[1024]}k L=512={sin_train[512]}k")
for L in (512, 1024, 3072):
    tr = (alibi_train[L] / sin_train[L] - 1) * 100
    ev = (alibi_eval[L] / sin_eval[L] - 1) * 100
    print(f"L={L} train_diff={tr:+.2f}% eval_diff={ev:+.2f}%")
assert sin_train[1024] == 26.0 and sin_train[512] == 28.5
assert (alibi_train[3072] / sin_train[3072] - 1) * 100 > 1.0
assert (alibi_eval[512] / sin_eval[512] - 1) * 100 > 3.0
