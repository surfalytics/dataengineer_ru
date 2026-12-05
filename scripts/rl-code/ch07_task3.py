import numpy as np


def softmax(q, t):
    z = np.asarray(q, dtype=float) / t
    e = np.exp(z - z.max())
    return e / e.sum()


q = np.array([10.0, 9.5, 9.0])
a = softmax(2 * q, 1.0)   # вознаграждения в 2 раза больше, T = 1.0
b = softmax(q, 0.5)       # прежние вознаграждения, T вдвое меньше
print("вознаграждения x2, T=1.0:", np.round(a, 3))
print("вознаграждения x1, T=0.5:", np.round(b, 3))
print("одинаковы:", bool(np.allclose(a, b)))
