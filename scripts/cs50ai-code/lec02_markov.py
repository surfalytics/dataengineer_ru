"""Цепь Маркова на погоде: моделирование, вероятность последовательности, забывание начала."""
import random
import numpy as np

states = ["sun", "rain"]
T = np.array([[0.8, 0.2],     # сегодня sun: завтра sun 0.8, rain 0.2
              [0.3, 0.7]])    # сегодня rain: завтра sun 0.3, rain 0.7
start = np.array([0.5, 0.5])
rng = random.Random(3)


def simulate(n):
    i = 0 if rng.random() < start[0] else 1
    days = [i]
    for _ in range(n - 1):
        i = 0 if rng.random() < T[i, 0] else 1
        days.append(i)
    return days


print("50 дней (S = sun, R = rain):")
print("".join("S" if d == 0 else "R" for d in simulate(50)))

# вероятность последовательности: старт * переходы
seq = [0, 0, 1, 1, 1]  # sun, sun, rain, rain, rain
p = start[seq[0]]
for a, b in zip(seq, seq[1:]):
    p *= T[a, b]
print("P(sun, sun, rain, rain, rain) =", round(p, 4))
print("P(дождь ещё три дня подряд | сегодня дождь) =", round(T[1, 1] ** 3, 3))

# распределение на n-й день, если сегодня sun: умножаем на матрицу n раз
print("\nсегодня sun, распределение [sun, rain] через n дней:")
for n in [1, 2, 3, 7, 30]:
    print(" ", n, np.round(np.array([1.0, 0.0]) @ np.linalg.matrix_power(T, n), 3))

# то же самое по модели: доля солнечных дней на длинной дистанции
long_run = simulate(100000)
print("доля sun за 100000 дней:", round(long_run.count(0) / len(long_run), 3))
