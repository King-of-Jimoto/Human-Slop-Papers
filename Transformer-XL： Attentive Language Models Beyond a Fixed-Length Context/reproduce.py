"""Transformer-XL Table 8 RECL percentages vs abstract claim."""
for r, xl, qr, tr in [(0.1, 900, 500, 128), (0.5, 800, 400, 128), (1.0, 700, 300, 128)]:
    print(f"r={r} vs_qrnn={round((xl/qr-1)*100,1)} vs_transformer={round((xl/tr-1)*100,1)}")
assert round((900/500-1)*100, 1) == 80.0
assert round((900/128-1)*100, 1) == 603.1
