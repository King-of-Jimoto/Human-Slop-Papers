"""MQA Section 2.4.1: bhmk vs bn^2 vs bnd."""
b, h, n, k, d = 1, 8, 128, 128, 1024
print(f"bhmk={b*h*n*k} bn2={b*n*n} bnd={b*n*d}")
assert b*h*n*k == b*n*d != b*n*n
print(f"control_n_eq_d bhmk={b*h*d*k} bn2={b*d*d}")
assert b*h*d*k == b*d*d
