# Задача 3: веса внимания и вектор контекста для трёх слов.
import numpy as np

scores = np.array([2.0, 1.0, 0.0])           # оценки внимания трёх слов
states = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])   # их скрытые состояния

weights = np.exp(scores) / np.exp(scores).sum()
context = weights @ states
print("веса:", np.round(weights, 3), "сумма:", round(weights.sum(), 3))
print("вектор контекста:", np.round(context, 3))
