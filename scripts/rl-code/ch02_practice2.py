import numpy as np

rng = np.random.default_rng(7)
returns = {s: [] for s in range(1, 5)}
for _ in range(10_000):
    s, visited = 1, []
    while s not in (0, 5):
        visited.append(s)
        s += 1 if rng.random() < 0.5 else -1
    G = 5.0 if s == 5 else -5.0           # штраф за обрыв
    for v in visited:                      # γ = 1: G одинаков для всех шагов
        returns[v].append(G)
V = [round(float(np.mean(returns[s])), 2) for s in range(1, 5)]
print(V, "теория:", [2 * s - 5 for s in range(1, 5)])
assert all(abs(v - (2 * s - 5)) < 0.3 for s, v in zip(range(1, 5), V))
