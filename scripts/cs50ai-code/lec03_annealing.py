"""Имитация отжига против hill climbing на ландшафте с двумя вершинами."""
import math
import random


def f(x):
    """Ландшафт: низкая вершина около x=20 и высокая около x=70."""
    return 10 * math.exp(-((x - 20) / 6) ** 2) + 25 * math.exp(-((x - 70) / 8) ** 2)


def hill_climb(x):
    while True:
        best = max((n for n in (x - 1, x + 1) if 0 <= n <= 99), key=f)
        if f(best) <= f(x):
            return x
        x = best


def anneal(x, steps, rng, start_temp=8):
    for t in range(1, steps + 1):
        temperature = start_temp * (1 - t / (steps + 1))   # остывает до нуля
        n = x + rng.choice((-1, 1))                 # случайный сосед
        if not 0 <= n <= 99:
            continue
        delta = f(n) - f(x)                         # ΔE: насколько сосед лучше
        if delta > 0 or rng.random() < math.exp(delta / temperature):
            x = n
    return x


print("hill climbing из x=10 останавливается в x =", hill_climb(10), "f =", round(f(hill_climb(10)), 2))
print("глобальный максимум в x = 70, f =", round(f(70), 2))

wins = 0
for seed in range(100):
    end = anneal(10, 20000, random.Random(seed))
    wins += abs(end - 70) <= 2
print("отжиг: из 100 запусков дошли до высокой вершины:", wins)

print("шанс принять ухудшение e^(ΔE/T):")
print("  ΔE \\ T      8.0     2.0     0.5")
for delta in (-0.5, -2, -5):
    row = "".join(f"{math.exp(delta / t):8.3f}" for t in (8.0, 2.0, 0.5))
    print(f"  {delta:5}   {row}")
