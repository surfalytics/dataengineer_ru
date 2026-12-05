import numpy as np


def entropy(p, base=2):
    p = np.asarray(p, dtype=float)
    p = p[p > 0]
    return float(-(p * np.log(p)).sum() / np.log(base)) + 0.0


p = [0.7, 0.2, 0.1]
print("энтропия, бит:", round(entropy(p), 3))
print("максимум для 3 действий:", round(float(np.log2(3)), 3))
print("энтропия, nat:", round(entropy(p, np.e), 3))
