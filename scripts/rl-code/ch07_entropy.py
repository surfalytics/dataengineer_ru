"""Глава 7: энтропия, softmax с температурой, мягкая ценность (soft value)."""
import numpy as np


def entropy(p, base=2):
    p = np.asarray(p, dtype=float)
    p = p[p > 0]                      # 0 * log 0 считаем нулём
    return float(-(p * np.log(p)).sum() / np.log(base)) + 0.0


def softmax(q, temperature):
    z = np.asarray(q, dtype=float) / temperature
    z = z - z.max()                   # так exp не переполняется
    e = np.exp(z)
    return e / e.sum()


def soft_value(q, temperature):
    z = np.asarray(q, dtype=float) / temperature
    m = z.max()
    return float(temperature * (m + np.log(np.exp(z - m).sum())))


print("Энтропия в битах")
print("  монета [0.5, 0.5]       ", round(entropy([0.5, 0.5]), 4))
print("  кубик из 6 граней       ", round(entropy([1 / 6] * 6), 4))
print("  кривая монета [0.9, 0.1]", round(entropy([0.9, 0.1]), 4))
print("  всегда одно действие    ", round(entropy([1.0, 0.0]), 4))

Q = [1.0, 0.8, 0.2]                   # ценности трёх действий
print("\nSoftmax от Q =", Q)
for T in [0.05, 0.5, 5.0]:
    p = softmax(Q, T)
    print(f"  T={T:<5} p={np.round(p, 3)}  энтропия={entropy(p):.3f} бит  V_soft={soft_value(Q, T):.3f}")
print("  max Q =", max(Q))
