"""PPO Eqs. (10)-(11): last-term exponent check with exact arithmetic."""
from fractions import Fraction

gamma, T, t = Fraction(1, 2), 2, 0
r = [Fraction(0), Fraction(8)]
correct = r[0] + gamma * r[1]
printed = gamma ** (T - t + 1) * r[1]
print(f"correct={float(correct)} printed_last_term={float(printed)}")
assert correct == 4 and printed == 1
# control: telescoping sum_{l=0}^{T-t-1} (gamma*lambda)^l delta_{t+l}, lambda=1, V=0
delta = [r[0] + gamma * 0 - 0, r[1]]  # delta_0 = r_0 - V0 + gamma*V1, V=0 -> 0; delta_1 = r_1
# with V identically 0, delta_t = r_t for t<T-? use direct definition below instead
delta = [Fraction(0), Fraction(8)]
gae = sum(gamma ** l * delta[t + l] for l in range(T - t))
print(f"gae_control={float(gae)}")
assert gae == correct
