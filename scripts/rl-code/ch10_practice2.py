"""Глава 10: решение задания 2."""
import numpy as np

a = np.array([210, 195, 230, 205, 220, 215, 200, 225], dtype=float)
b = np.array([190, 185, 205, 170, 200, 180, 195, 160], dtype=float)
va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
t = (a.mean() - b.mean()) / np.sqrt(va + vb)
df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
print(f"средние: {a.mean():.1f} и {b.mean():.1f}, t = {t:.2f}, df = {df:.1f}")
