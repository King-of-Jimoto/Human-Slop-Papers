"""DeBERTa GLUE average from components."""
print(f"glue_avg={719.0/8:.2f} printed=90.00")
print(f"squad_gain={90.7-89.4:.1f} claimed=2.3")
assert abs(719.0/8-89.875) < 1e-9
