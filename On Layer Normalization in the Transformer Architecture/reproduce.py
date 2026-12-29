"""Pre-LN Section 4.2: 500k/700k speed-up arithmetic."""
print(f"as_written_pre_over_post={700/500}")
print(f"swapped_fewer_updates_pct={round((1-500/700)*100,1)}")
assert 700/500 == 1.4
