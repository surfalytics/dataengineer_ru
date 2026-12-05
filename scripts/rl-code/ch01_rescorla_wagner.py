"""Глава 1: модель Рескорлы — Вагнера (кролик, звук и свет). Ценность как скалярное произведение."""
import numpy as np


def update(w, s, outcome, alpha):
    """Один шаг: предсказание V = w · s, ошибка delta, новые веса."""
    v = w @ s
    delta = outcome - v
    return w + alpha * delta * s, v, delta


# Пример: звук и свет считались одинаково важными, а на один свет кролик не моргнул
w = np.array([1.0, 1.0])
s = np.array([0.0, 1.0])
w, v, delta = update(w, s, outcome=0.0, alpha=1.0)
print("V =", v, " delta =", delta, " новые веса =", w)

# Блокировка: сначала учим звук, потом звук вместе со светом, потом даём один свет
w = np.zeros(2)
phases = [("звук", [1, 0]), ("звук + свет", [1, 1])]
for name, s in phases:
    for _ in range(30):
        w, _, _ = update(w, np.array(s, dtype=float), outcome=1.0, alpha=0.3)
    print(f"после фазы «{name}»: w = {np.round(w, 3)}")
print("предсказание для одного света:", round(float(w @ np.array([0.0, 1.0])), 3))
