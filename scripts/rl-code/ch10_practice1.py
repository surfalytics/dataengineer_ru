"""Глава 10: решение задания 1."""
curve = [20, 35, 50, 60, 72, 80, 88, 93, 96, 97, 98, 99]  # return по эпизодам, оптимум = 100
regret = sum(100 - r for r in curve)
near = next(i + 1 for i, r in enumerate(curve) if r >= 95)
print("regret =", regret, " эпизод, где return >= 95:", near)
