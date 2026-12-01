"""Задача 3: цепь Маркова для статуса сервиса. Матрица и моделирование."""
import random
import numpy as np

# состояния: 0 = ok, 1 = down
T = np.array([[0.95, 0.05],   # сегодня ok: завтра ok 0.95, down 0.05
              [0.60, 0.40]])  # сегодня down: завтра ok 0.60, down 0.40

# 1) точный ответ: сегодня ok, какова вероятность, что через 3 дня сервис лежит
exact = np.linalg.matrix_power(T, 3)[0, 1]
print("точно: P(down через 3 дня | сегодня ok) =", round(float(exact), 4))

# 2) проверка моделированием: 20 000 запусков по 3 перехода
rng = random.Random(11)
runs, down = 20000, 0
for _ in range(runs):
    state = 0
    for _ in range(3):
        state = 0 if rng.random() < T[state, 0] else 1
    down += state
print("моделирование:", round(down / runs, 4))

# 3) долгая доля простоя: возводим матрицу в большую степень
print("доля простоя в долгой перспективе:", round(float(np.linalg.matrix_power(T, 200)[0, 1]), 4))
