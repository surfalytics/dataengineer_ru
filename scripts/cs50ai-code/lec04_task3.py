# Задача 3: ε-жадная стратегия на трёх игровых автоматах
import random

PROBS = [0.2, 0.5, 0.8]   # настоящая вероятность выигрыша; агент её не знает


def run(epsilon, seed, steps=2000):
    rng = random.Random(seed)
    q = [0.0, 0.0, 0.0]        # оценка ценности каждого автомата
    counts = [0, 0, 0]
    total = 0
    for _ in range(steps):
        if rng.random() < epsilon:
            arm = rng.randrange(3)                      # исследуем
        else:
            best = max(q)
            arm = rng.choice([i for i in range(3) if q[i] == best])  # используем
        reward = 1 if rng.random() < PROBS[arm] else 0
        counts[arm] += 1
        q[arm] += (reward - q[arm]) / counts[arm]      # среднее по всем попыткам
        total += reward
    return total / steps


for epsilon in (0.0, 0.1, 0.5):
    avg = sum(run(epsilon, seed) for seed in range(20)) / 20
    print(f"epsilon={epsilon}: среднее вознаграждение за шаг {avg:.3f}")
