# Dropout: на обучении случайно гасим нейроны, на проверке используем все.
import numpy as np

rng = np.random.default_rng(7)
h = np.array([0.8, 1.2, 0.5, 2.0, 1.0, 0.3, 1.5, 0.9])  # выходы скрытого слоя
rate = 0.5

print("выходы слоя:", h)
for step in range(1, 4):
    mask = rng.random(h.size) >= rate        # True = нейрон остался
    out = h * mask / (1 - rate)              # оставшиеся усиливаем, чтобы сумма не менялась
    print(f"шаг {step}: маска={mask.astype(int)}  выход={np.round(out, 1)}")

# В среднем по многим шагам сигнал не меняется
avg = np.mean([h * (rng.random(h.size) >= rate) / (1 - rate) for _ in range(10000)], axis=0)
print("среднее по 10000 шагам:", np.round(avg, 2))
print("на проверке dropout выключен, слой отдаёт:", h)
