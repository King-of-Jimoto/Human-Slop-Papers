"""Codex headline values vs Table 1 rounding."""
print(f"gptj_pass1_table=11.62 rounds_to={round(11.62,1)} claimed=11.4")
print(f"codex12b_pass100_table=72.31 rounds_to={round(72.31,1)} claimed=70.2")
print(f"control_codex12b_pass1=28.81 rounds_to={round(28.81,1)} claimed=28.8")
assert round(11.62,1)==11.6 and round(72.31,1)==72.3
