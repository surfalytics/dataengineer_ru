"""Задача 1: hill climbing с перезапусками на ландшафте с несколькими вершинами."""
import math
import random


def score(x):
    return 30 * math.sin(x / 9) + 20 * math.sin(x / 4.5 + 1) + 0.1 * x


def hill_climb(x):
    """Идём к лучшему соседу x-1 или x+1 (0..199), пока он лучше."""
    while True:
        best = max((n for n in (x - 1, x + 1) if 0 <= n <= 199), key=score)
        if score(best) <= score(x):
            return x
        x = best


ends = {hill_climb(s) for s in range(200)}
print("локальных максимумов (куда приводит hill climbing):", len(ends))

global_x = max(range(200), key=score)
print("глобальный максимум: x =", global_x, "score =", round(score(global_x), 2))

reach = sum(hill_climb(s) == global_x for s in range(200))
print("из 200 стартов доходят до глобального:", reach)

rng = random.Random(4)
best_x = max((hill_climb(rng.randrange(200)) for _ in range(5)), key=score)
print("лучший из 5 случайных перезапусков: x =", best_x, "score =", round(score(best_x), 2))
