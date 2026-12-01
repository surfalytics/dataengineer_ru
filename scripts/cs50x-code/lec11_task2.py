# Задача 2: одна прямая не решает XOR.
import numpy as np


def train(points, labels, epochs=1000):
    X = np.hstack([points, np.ones((len(points), 1))])
    w = np.zeros(3)
    for _ in range(epochs):
        for row, label in zip(X, labels):
            if (1 if row @ w > 0 else -1) != label:
                w += label * row
    return (np.where(X @ w > 0, 1, -1) == labels).sum()


points = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
print("OR:  верно", train(points, np.array([-1, 1, 1, 1])), "из 4")
print("XOR: верно", train(points, np.array([-1, 1, 1, -1])), "из 4")
