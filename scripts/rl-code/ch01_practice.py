"""Глава 1: решения заданий практики."""
import numpy as np

# Задание 1: один шаг обновления весов
w = np.array([0.2, 0.4])
s = np.array([1.0, 1.0])
alpha = 0.5
v = w @ s
delta = 1.0 - v
print("V =", round(float(v), 2), " delta =", round(float(delta), 2), " новые веса =", w + alpha * delta * s)

# Задание 2: сколько проб нужно, чтобы предсказание для звука дошло до 0,95
for alpha in (0.1, 0.5):
    w, trials = np.zeros(2), 0
    while w[0] < 0.95:
        w = w + alpha * (1.0 - w[0]) * np.array([1.0, 0.0])
        trials += 1
    print(f"alpha = {alpha}: {trials} проб")
