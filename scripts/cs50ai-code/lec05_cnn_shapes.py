# Прямой проход свёрточной сети из лекции на случайных весах: следим за размерами.
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

rng = np.random.default_rng(0)
img = rng.random((28, 28))                       # как картинка цифры из MNIST: 28x28, один канал

K = rng.normal(0, 0.3, (3, 3, 32))               # 32 фильтра 3x3
conv = np.einsum("ijkl,klf->ijf", sliding_window_view(img, (3, 3)), K)
conv = np.maximum(conv, 0)                       # ReLU
print("после свёртки:   ", conv.shape)

pooled = conv.reshape(13, 2, 13, 2, 32).max(axis=(1, 3))
print("после pooling 2x2:", pooled.shape)

flat = pooled.ravel()
print("после flatten:   ", flat.shape)

W1 = rng.normal(0, 0.02, (flat.size, 128))
hid = np.maximum(flat @ W1, 0)
W2 = rng.normal(0, 0.1, (128, 10))
scores = hid @ W2
p = np.exp(scores - scores.max()); p /= p.sum()
print("выход softmax:   ", p.shape, "сумма =", round(float(p.sum()), 6))

params = {"свёртка 32 фильтра 3x3": 3 * 3 * 32 + 32,
          "Dense 128": flat.size * 128 + 128,
          "Dense 10": 128 * 10 + 10}
for name, count in params.items():
    print(f"параметров, {name}: {count:,}".replace(",", " "))
print("всего:", f"{sum(params.values()):,}".replace(",", " "))
dense_same = 28 * 28 * (26 * 26 * 32)
print("слой Dense с тем же числом выходов, что у свёртки:", f"{dense_same:,}".replace(",", " "), "весов")
