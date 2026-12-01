# Один шаг обратного распространения ошибки на сети 2-2-1 с числами, которые видно глазами.
import numpy as np


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


x = np.array([1.0, 0.0])
y = 1.0
W1 = np.array([[0.5, -0.4], [0.3, 0.8]])  # строка = один скрытый нейрон
b1 = np.array([0.1, -0.2])
W2 = np.array([0.7, -0.6])
b2 = 0.05


def forward(W1, b1, W2, b2):
    h = sigmoid(W1 @ x + b1)
    out = sigmoid(W2 @ h + b2)
    return h, out, 0.5 * (out - y) ** 2


h, out, L = forward(W1, b1, W2, b2)
print(f"прямой проход: скрытые={np.round(h, 3)}  выход={out:.3f}  потери={L:.4f}")

# Назад: ошибка выхода, потом ошибка каждого скрытого нейрона через веса W2
d_out = (out - y) * out * (1 - out)
d_h = (W2 * d_out) * h * (1 - h)
gW2, gb2 = d_out * h, d_out
gW1, gb1 = np.outer(d_h, x), d_h
print(f"ошибка выхода: {d_out:.4f}")
print(f"ошибка скрытых нейронов: {np.round(d_h, 4)}")
print(f"градиент W2: {np.round(gW2, 4)}")

# Проверка: численный градиент одного веса совпадает с обратным распространением
eps = 1e-6
W1p = W1.copy()
W1p[0, 0] += eps
numeric = (forward(W1p, b1, W2, b2)[2] - L) / eps
print(f"градиент W1[0,0]: backprop={gW1[0, 0]:.6f}  численно={numeric:.6f}")

# Шаг градиентного спуска
lr = 1.0
W1, b1, W2, b2 = W1 - lr * gW1, b1 - lr * gb1, W2 - lr * gW2, b2 - lr * gb2
print(f"после шага: выход={forward(W1, b1, W2, b2)[1]:.3f}  потери={forward(W1, b1, W2, b2)[2]:.4f}")
