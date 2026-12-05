import numpy as np


def softmax(q, t):
    z = np.asarray(q, dtype=float) / t
    e = np.exp(z - z.max())
    return e / e.sum()


q = [2.0, 1.5, 0.5]
grid = [0.1, 0.2, 0.3, 0.5, 0.8, 1.0, 1.5, 2.0]
for t in grid:
    print(f"T={t:<4} доля лучшего действия {softmax(q, t).max():.3f}")
print("первая T с долей <= 0.6:", next(t for t in grid if softmax(q, t).max() <= 0.6))
