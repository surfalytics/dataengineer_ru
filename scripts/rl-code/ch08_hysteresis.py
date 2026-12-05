"""Глава 8: два независимых агента в игре "лазание" (climbing game), TD-гистерезис."""
import random

PAYOFF = [[11, -30, 0], [-30, 7, 6], [0, 0, 5]]  # общая награда за пару действий


def train(beta, seed, steps=3000, alpha=0.1):
    rng = random.Random(seed)
    q = [[0.0] * 3, [0.0] * 3]
    for t in range(steps):
        eps = max(0.05, 1 - t / 1500)           # исследование затухает
        acts = [rng.randrange(3) if rng.random() < eps else max(range(3), key=q[i].__getitem__)
                for i in range(2)]
        r = PAYOFF[acts[0]][acts[1]]
        for i in range(2):
            delta = r - q[i][acts[i]]
            q[i][acts[i]] += alpha * (1.0 if delta >= 0 else beta) * delta  # плохие новости идут медленнее
    return tuple(max(range(3), key=q[i].__getitem__) for i in range(2))


for beta in (1.0, 0.5, 0.1):
    best = sum(train(beta, s) == (0, 0) for s in range(200))
    print(f"beta = {beta}: лучшую пару (0, 0) нашли {best} из 200 запусков")
