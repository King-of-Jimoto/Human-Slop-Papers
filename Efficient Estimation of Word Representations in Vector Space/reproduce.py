"""Word2Vec Table 4 RNNLM Total vs stated question counts."""
sem_n, syn_n = 8869, 10675
rows = [("RNNLM 80d",4.9,18.4,12.7),("RNNLM 640d",8.6,36.5,24.6),
        ("CBOW 300d (control)",15.5,53.1,36.1),("Skip-gram 300d (control)",50.0,55.9,53.3)]
for name, sem, syn, printed in rows:
    w = (sem_n*sem + syn_n*syn)/(sem_n+syn_n)
    print(f"{name} weighted={w:.2f} printed={printed} gap={printed-w:+.2f}")
assert abs((sem_n*4.9+syn_n*18.4)/19544 - 12.27) < 0.01
assert abs((sem_n*8.6+syn_n*36.5)/19544 - 23.84) < 0.01
print("RNNLM Totals are inconsistent with the stated denominators")
