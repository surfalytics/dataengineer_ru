# Три функции активации и softmax на маленьких числах.
import numpy as np


def step(z):
    return (z >= 0).astype(int)


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def relu(z):
    return np.maximum(z, 0)


def softmax(scores):
    e = np.exp(scores - scores.max())  # вычитаем максимум, чтобы не было переполнения
    return e / e.sum()


z = np.array([-2.0, -1.0, 0.0, 1.0, 3.0])
print("z        ", z)
print("step     ", step(z))
print("sigmoid  ", np.round(sigmoid(z), 3))
print("relu     ", relu(z))

# Наш пример: четыре выхода сети, по одному на тип погоды
classes = ["дождь", "солнце", "облачно", "снег"]
scores = np.array([1.0, 2.8, 1.7, 1.0])
p = softmax(scores)
print("softmax:")
for c, s, pi in zip(classes, scores, p):
    print(f"  {c:8s} счёт={s:.1f}  вероятность={pi:.3f}")
print("сумма вероятностей:", round(float(p.sum()), 6))
print("выбираем:", classes[int(p.argmax())])
