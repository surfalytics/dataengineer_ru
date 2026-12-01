# Перцептрон: учимся делить синие и красные точки прямой a*x + b*y + c.
import numpy as np

rng = np.random.default_rng(0)
points = rng.uniform(0, 10, size=(200, 2))              # координаты (x, y)
labels = np.where(points[:, 1] > 0.5 * points[:, 0] + 1, 1, -1)  # 1 = синяя, -1 = красная

w = np.zeros(3)                                         # a, b, c
X = np.hstack([points, np.ones((len(points), 1))])      # добавляем 1 для c

for epoch in range(1, 101):
    errors = 0
    for row, label in zip(X, labels):
        guess = 1 if row @ w > 0 else -1
        if guess != label:                              # ошиблись: сдвигаем прямую
            w += label * row * 0.1
            errors += 1
    if epoch in (1, 2, 5) or errors == 0:
        print(f"эпоха {epoch}: ошибок {errors}")
    if errors == 0:
        break

predictions = np.where(X @ w > 0, 1, -1)
print("a, b, c =", np.round(w, 2))
print("точность:", (predictions == labels).mean())
print("точка (1, 9):", "синяя" if np.array([1, 9, 1]) @ w > 0 else "красная")
