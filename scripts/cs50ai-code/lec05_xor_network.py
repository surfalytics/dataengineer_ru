# XOR: один нейрон не справляется, сеть со скрытым слоем справляется.
import numpy as np

X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], float)
y = np.array([[0], [1], [1], [0]], float)


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def train(hidden, epochs=3000, lr=1.0, seed=1):
    rng = np.random.default_rng(seed)
    if hidden:
        W1, b1 = rng.normal(0, 1, (2, hidden)), np.zeros(hidden)
        W2, b2 = rng.normal(0, 1, (hidden, 1)), np.zeros(1)
    else:
        W2, b2 = rng.normal(0, 1, (2, 1)), np.zeros(1)
    for e in range(epochs + 1):
        h = np.tanh(X @ W1 + b1) if hidden else X
        p = sigmoid(h @ W2 + b2)
        loss = -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))
        if e % 1000 == 0:
            print(f"  эпоха {e:4d}  потери={loss:.3f}")
        d_out = (p - y) / len(X)          # ошибка на выходе
        gW2, gb2 = h.T @ d_out, d_out.sum(0)
        if hidden:
            d_h = (d_out @ W2.T) * (1 - h ** 2)   # ошибка пришла назад через W2
            W1, b1 = W1 - lr * (X.T @ d_h), b1 - lr * d_h.sum(0)
        W2, b2 = W2 - lr * gW2, b2 - lr * gb2
    return np.round(p.ravel(), 2)


print("Без скрытого слоя:")
print("  ответы сети:", train(0))
print("Со скрытым слоем из 4 нейронов:")
print("  ответы сети:", train(4))
print("нужно: [0 1 1 0]")
