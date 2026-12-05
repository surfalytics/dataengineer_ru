"""Глава 6: KL divergence в битах и обрезанная цель PPO."""
import numpy as np


def kl(p, q):
    p, q = np.asarray(p, float), np.asarray(q, float)
    mask = p > 0                                        # слагаемые с P(x) = 0 равны нулю
    return float(np.sum(p[mask] * np.log2(p[mask] / q[mask])))


fair_coin = [0.5, 0.5]
biased_coin = [0.8, 0.2]
fair_die = [1 / 6] * 6
biased_die = [0.10, 0.10, 0.10, 0.15, 0.20, 0.35]
print("честная || честная монета:", round(kl(fair_coin, fair_coin), 3))
print("честная || смещённая монета:", round(kl(fair_coin, biased_coin), 3))
print("смещённая || честная монета:", round(kl(biased_coin, fair_coin), 3))
print("честная || смещённая кость:", round(kl(fair_die, biased_die), 3))

eps = 0.2
print("\nPPO: значение цели min(r*A, clip(r, 0.8, 1.2)*A)")
print("  r     A=+1    A=-1")
for r in (0.5, 0.8, 1.0, 1.2, 1.5):
    row = []
    for adv in (1.0, -1.0):
        row.append(min(r * adv, float(np.clip(r, 1 - eps, 1 + eps)) * adv))
    print(f"{r:>4}  {row[0]:>6.2f}  {row[1]:>6.2f}")
