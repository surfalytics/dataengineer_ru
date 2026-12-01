# Задача 3: какой epsilon лучше? Усредняем по 20 запускам.
import random

TRUE_MEAN = [6.0, 8.0, 5.0]


def average_reward(epsilon, seed, visits=300):
    rng = random.Random(seed)
    value = [0.0] * 3
    count = [0] * 3
    total = 0.0
    for _ in range(visits):
        if rng.random() < epsilon:
            dish = rng.randrange(3)
        else:
            dish = value.index(max(value))
        reward = rng.gauss(TRUE_MEAN[dish], 1.0)
        count[dish] += 1
        value[dish] += (reward - value[dish]) / count[dish]
        total += reward
    return total / visits


for eps in (0.0, 0.01, 0.1, 0.5):
    runs = [average_reward(eps, seed) for seed in range(20)]
    print(f"epsilon={eps}: средняя оценка {sum(runs) / len(runs):.2f}")
