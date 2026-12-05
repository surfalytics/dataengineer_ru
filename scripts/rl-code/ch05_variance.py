"""Глава 5: baseline снижает разброс градиента. Два действия, вознаграждение всегда положительное."""
import numpy as np

rng = np.random.default_rng(0)
theta = 0.0                               # логит действия 1; pi(1) = sigmoid(theta)
p1 = 1 / (1 + np.exp(-theta))
mean_return = {0: 100.0, 1: 105.0}        # действие 1 чуть лучше, но обе суммы большие
n = 20000


def grad_samples(baseline):
    a = (rng.random(n) < p1).astype(int)
    g = np.where(a == 1, mean_return[1], mean_return[0]) + rng.normal(0, 5, n)
    score = np.where(a == 1, 1 - p1, -p1)  # d ln pi(a) / d theta
    return (g - baseline) * score


true_mean_g = p1 * mean_return[1] + (1 - p1) * mean_return[0]
for name, b in [("без baseline", 0.0), ("baseline = среднее", true_mean_g)]:
    est = grad_samples(b)
    print(f"{name:20s} среднее градиента = {est.mean():5.2f}   std = {est.std():6.2f}")
