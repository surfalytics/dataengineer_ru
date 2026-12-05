"""Глава 4: три приёма Rainbow на маленьких числах: распределение, приоритеты, dueling."""
import numpy as np

rng = np.random.default_rng(0)

# 1. Distributional RL: среднее скрывает два исхода
returns = rng.choice([-1.0, 1.0], size=1000)  # у обрыва: -1 при падении, +1 при успехе
print("среднее вознаграждение:", round(float(returns.mean()), 3))
bins = np.linspace(-1, 1, 5)  # гистограмма на 4 корзины вместо 51 у C51
hist, _ = np.histogram(returns, bins=bins)
print("гистограмма (корзины от -1 до 1):", (hist / hist.sum()).round(2).tolist())

# 2. Prioritized experience replay: вероятность пропорциональна |TD-ошибке|
td_error = np.array([0.1, 0.1, 0.1, 0.1, 2.6])
p = np.abs(td_error) / np.abs(td_error).sum()
print("вероятности выбора:", p.round(2).tolist())
picked = rng.choice(5, size=10_000, p=p)
print("как часто выбран переход 4:", round(float((picked == 4).mean()), 2), "(при равномерной выборке было бы 0.2)")

# 3. Dueling: Q = V + (A - среднее A)
v = 5.0
adv = np.array([1.0, -1.0])  # два действия
q = v + adv - adv.mean()
print("Q =", q.tolist(), " среднее Q =", q.mean(), "= V")
