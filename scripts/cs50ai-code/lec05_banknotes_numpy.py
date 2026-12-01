# Наша версия примера с банкнотами: сеть 4-8-1 на numpy, данные сгенерированы.
import numpy as np

rng = np.random.default_rng(3)
n = 1000
y = rng.integers(0, 2, n)                       # 1 = подделка
shift = np.array([-2.5, -3.0, 1.5, 0.5])        # подделки смещены по четырём признакам
X = rng.normal(0, 1.5, (n, 4)) + y[:, None] * shift

order = rng.permutation(n)                      # 60% обучение, 40% проверка
cut = int(n * 0.6)
tr, te = order[:cut], order[cut:]
mu, sd = X[tr].mean(0), X[tr].std(0)
Xtr, Xte = (X[tr] - mu) / sd, (X[te] - mu) / sd
ytr, yte = y[tr].astype(float), y[te].astype(float)


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


W1 = rng.normal(0, np.sqrt(2 / 4), (4, 8)); b1 = np.zeros(8)   # скрытый слой, 8 нейронов, ReLU
W2 = rng.normal(0, np.sqrt(1 / 8), (8, 1)); b2 = np.zeros(1)   # выход, sigmoid


def predict(A):
    return sigmoid(np.maximum(A @ W1 + b1, 0) @ W2 + b2).ravel()


lr, batch = 0.1, 32
for epoch in range(1, 21):
    perm = rng.permutation(cut)
    for s in range(0, cut, batch):
        i = perm[s:s + batch]
        h = np.maximum(Xtr[i] @ W1 + b1, 0)
        p = sigmoid(h @ W2 + b2).ravel()
        d_out = ((p - ytr[i]) / len(i))[:, None]       # ошибка выхода
        d_h = (d_out @ W2.T) * (h > 0)                 # ошибка скрытого слоя
        W2 -= lr * h.T @ d_out; b2 -= lr * d_out.sum(0)
        W1 -= lr * Xtr[i].T @ d_h; b1 -= lr * d_h.sum(0)
    if epoch in (1, 5, 10, 20):
        acc = np.mean((predict(Xtr) > 0.5) == ytr)
        print(f"эпоха {epoch:2d}: точность на обучении {acc:.3f}")

print(f"точность на проверке: {np.mean((predict(Xte) > 0.5) == yte):.3f}")
