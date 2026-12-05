import numpy as np

rng = np.random.default_rng(0)
items = rng.normal(size=(100_000, 16))      # embedding каждого из 100 000 товаров
state = rng.normal(size=16)                 # представление пользователя

scores = items @ state                      # оценка каждого действия одним умножением
k = 5
top = np.argpartition(scores, -k)[-k:]      # k лучших без полной сортировки
top = top[np.argsort(-scores[top])]
print("топ-5 товаров:", top.tolist())
print("оценки:", np.round(scores[top], 2).tolist())
print("совпадает с полной сортировкой:", top.tolist() == np.argsort(-scores)[:k].tolist())
