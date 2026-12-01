# Задача 2: какая постоянная прогноза минимизирует L1, а какая L2
import numpy as np

sales = np.array([10, 12, 11, 13, 12, 100])   # в последнем месяце был выброс
candidates = np.arange(0, 120.01, 0.1)        # пробуем прогнозы от 0 до 120

l1 = [np.abs(sales - c).sum() for c in candidates]
l2 = [((sales - c) ** 2).sum() for c in candidates]

print("лучший прогноз по L1:", round(float(candidates[np.argmin(l1)]), 1))
print("лучший прогноз по L2:", round(float(candidates[np.argmin(l2)]), 1))
print("среднее:", round(float(sales.mean()), 1), "медиана:", float(np.median(sales)))
