# Задача 1: выбрать k для метода ближайших соседей перекрёстной проверкой по 5 блокам
import numpy as np

rng = np.random.default_rng(1)
n = 100
X = np.vstack([rng.normal([0, 0], 1.2, (n, 2)), rng.normal([2, 2], 1.2, (n, 2))])
y = np.array([0] * n + [1] * n)
order = rng.permutation(len(X))
X, y = X[order], y[order]


def knn_predict(X_train, y_train, X_test, k):
    dist = np.linalg.norm(X_test[:, None, :] - X_train[None, :, :], axis=2)
    nearest = np.argsort(dist, axis=1)[:, :k]
    votes = y_train[nearest].sum(axis=1)       # сколько соседей из класса 1
    return (votes * 2 > k).astype(int)


folds = np.array_split(np.arange(len(X)), 5)
for k in (1, 3, 5, 9, 15, 31):
    scores = []
    for i in range(5):
        test = folds[i]
        train = np.concatenate([folds[j] for j in range(5) if j != i])
        pred = knn_predict(X[train], y[train], X[test], k)
        scores.append((pred == y[test]).mean())
    print(f"k={k:>2}: средняя точность {np.mean(scores):.3f}")
