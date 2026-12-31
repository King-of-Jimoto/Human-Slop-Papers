"""SimCLR Appendix B.8.2 vs Table B.5 recount."""
from decimal import Decimal

names = "Food CIFAR10 CIFAR100 Birdsnap SUN397 Cars Aircraft VOC2007 DTD Pets Caltech101 Flowers".split()
sim = [Decimal(x) for x in "88.2 97.7 85.9 75.9 63.5 91.3 88.1 84.1 73.2 89.2 92.1 97.0".split()]
sup = [Decimal(x) for x in "88.3 97.5 86.4 75.8 64.3 92.1 86.0 85.0 74.6 92.1 93.3 97.6".split()]
sup_wins = [n for n, a, b in zip(names, sim, sup) if b > a]
sim_wins = [n for n, a, b in zip(names, sim, sup) if a > b]
print(f"supervised higher: {len(sup_wins)} of 12 (stated: 10 of 12)")
print(f"SimCLR higher: {len(sim_wins)} of 12 {sim_wins}")
print(f"76.3 - 69.3 = {Decimal('76.3') - Decimal('69.3')} (stated: 6.8)")
print(f"control 78.3 - 76.5 = {Decimal('78.3') - Decimal('76.5')} (stated: 1.8)")
assert len(sup_wins) == 9 and len(sim_wins) == 3
