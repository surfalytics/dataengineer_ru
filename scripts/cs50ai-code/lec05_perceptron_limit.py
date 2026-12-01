# Предел одного нейрона: перебираем веса для OR, AND и XOR.
import itertools

import numpy as np


def step(z):
    return 1 if z >= 0 else 0


def unit(x1, x2, w1, w2, w0):
    return step(w0 + w1 * x1 + w2 * x2)


# Веса от -3 до 3 с шагом 0.5: может ли один нейрон выучить функцию?
tables = {
    "OR": {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 1},
    "AND": {(0, 0): 0, (0, 1): 0, (1, 0): 0, (1, 1): 1},
    "XOR": {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0},
}
grid = np.arange(-3, 3.01, 0.5)
print(f"Перебор {len(grid) ** 3} наборов весов (w0, w1, w2):")
for name, table in tables.items():
    best, perfect = 0, 0
    for w0, w1, w2 in itertools.product(grid, repeat=3):
        ok = sum(unit(x1, x2, w1, w2, w0) == y for (x1, x2), y in table.items())
        best = max(best, ok)
        perfect += ok == 4
    print(f"  {name}: лучший результат {best} из 4, точных наборов: {perfect}")
