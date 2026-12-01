# Градиентный спуск: сначала один вес, потом три варианта на настоящей задаче.
import numpy as np

# --- Часть 1. Один вес. Потери L(w) = (w - 3)^2, градиент = 2 (w - 3)
w, lr = 0.0, 0.1
print("Один вес, скорость обучения 0.1:")
for step in range(6):
    grad = 2 * (w - 3)
    print(f"  шаг {step}: w={w:.3f}  потери={(w - 3) ** 2:.3f}  градиент={grad:.3f}")
    w -= lr * grad

# --- Часть 2. Логистический нейрон на двух облаках точек
rng = np.random.default_rng(5)
n = 200
X = np.vstack([rng.normal([-1, -1], 1.0, (n // 2, 2)), rng.normal([1, 1], 1.0, (n // 2, 2))])
y = np.array([0] * (n // 2) + [1] * (n // 2))


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def loss(w, b):
    p = sigmoid(X @ w + b)
    return -np.mean(y * np.log(p + 1e-12) + (1 - y) * np.log(1 - p + 1e-12))


def train(batch, epochs, lr, seed=0):
    r = np.random.default_rng(seed)
    w, b, updates = r.normal(0, 1, 2), 0.0, 0
    for _ in range(epochs):
        order = r.permutation(n)
        for s in range(0, n, batch):
            idx = order[s:s + batch]
            err = sigmoid(X[idx] @ w + b) - y[idx]  # ошибка на каждой точке
            w = w - lr * (X[idx].T @ err) / len(idx)
            b = b - lr * err.mean()
            updates += 1
    return w, b, updates


print("Три варианта, 10 эпох, скорость обучения 0.1:")
for name, batch in [("весь набор", n), ("мини-пакет 20", 20), ("одна точка", 1)]:
    w, b, updates = train(batch, 10, 0.1)
    acc = np.mean((sigmoid(X @ w + b) > 0.5) == y)
    print(f"  {name:14s} шагов={updates:5d}  потери={loss(w, b):.3f}  точность={acc:.2f}")
