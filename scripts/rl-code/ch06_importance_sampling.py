"""Глава 6: importance sampling. Катаем честную кость, а оцениваем среднее смещённой."""
import numpy as np

values = np.arange(1, 7)
f = np.full(6, 1 / 6)                                   # честная кость: её мы можем бросать
g = np.array([0.10, 0.10, 0.10, 0.15, 0.20, 0.35])      # смещённая кость: её бросать нельзя
print("точное среднее честной кости:", round(float(values @ f), 2))
print("точное среднее смещённой кости:", round(float(values @ g), 2))

rng = np.random.default_rng(0)
rolls = rng.integers(1, 7, size=100_000)                # броски честной кости
weights = g[rolls - 1] / f[rolls - 1]                   # поправка g(x) / f(x)
for n in (100, 1_000, 100_000):
    plain = rolls[:n].mean()                            # обычное среднее: оценивает честную кость
    corrected = (rolls[:n] * weights[:n]).mean()        # со взвешиванием: оценивает смещённую
    print(f"n={n:>6}: среднее без поправки {plain:.2f}, с поправкой {corrected:.2f}")
