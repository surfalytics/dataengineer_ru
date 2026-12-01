# Внимание на игрушечных векторах: оценки, веса и вектор контекста.
import numpy as np

words = ["what", "is", "the", "capital", "of", "Massachusetts"]
# Наш пример: скрытые состояния энкодера заданы вручную.
# Измерения: «слово вопроса», «про столицу», «про штат».
hidden = np.array([
    [1.0, 0.0, 0.0],   # what
    [0.5, 0.0, 0.0],   # is
    [0.2, 0.0, 0.0],   # the
    [0.0, 2.0, 0.0],   # capital
    [0.2, 0.0, 0.0],   # of
    [0.0, 0.0, 2.0],   # Massachusetts
])
# Что ищет декодер, когда пишет последнее слово ответа.
query = np.array([0.0, 1.0, 1.0])

scores = hidden @ query                      # оценка внимания: скалярное произведение
weights = np.exp(scores) / np.exp(scores).sum()   # softmax: веса с суммой 1
context = weights @ hidden                   # взвешенная сумма состояний

for w, s, a in zip(words, scores, weights):
    print(f"{w:14s} оценка {s:.1f}  вес {a:.2f}")
print("сумма весов:", round(weights.sum(), 2))
print("вектор контекста:", np.round(context, 2))
