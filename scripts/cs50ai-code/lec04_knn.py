# Метод ближайших соседей: предсказываем дождь по влажности и давлению
import math
from collections import Counter

# (влажность, давление) -> метка: 1 — дождь, 0 — нет дождя
days = [
    ((0.80, 0.30), 1), ((0.75, 0.40), 1), ((0.70, 0.35), 1),
    ((0.85, 0.25), 1), ((0.65, 0.45), 1),
    ((0.20, 0.80), 0), ((0.30, 0.70), 0), ((0.25, 0.90), 0),
    ((0.35, 0.75), 0), ((0.40, 0.60), 0),
    ((0.68, 0.41), 0),  # шумный день: всё похоже на дождь, но дождя не было
]


def predict(point, k):
    # сортируем дни по расстоянию до новой точки и берём k первых
    near = sorted(days, key=lambda d: math.dist(point, d[0]))[:k]
    votes = Counter(label for _, label in near)  # каждый сосед голосует за свою метку
    return votes.most_common(1)[0][0], [label for _, label in near]


new_day = (0.67, 0.40)
print("ближайший сосед на расстоянии", round(min(math.dist(new_day, d[0]) for d in days), 3))
for k in (1, 3, 5):
    label, near_labels = predict(new_day, k)
    print(f"k={k}: метки соседей {near_labels} -> {'дождь' if label else 'нет дождя'}")
