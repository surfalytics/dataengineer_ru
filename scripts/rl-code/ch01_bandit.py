"""Глава 1: исследование и использование. Две рекламы, A/B-тест против epsilon-greedy."""
import sys
import numpy as np

CLICK_RATE = [0.05, 0.08]  # настоящие доли кликов; агент их не знает
VIEWS, RUNS = 2000, 200


def total_clicks(eps, rng):
    counts, clicks, total = np.zeros(2), np.zeros(2), 0
    for t in range(VIEWS):
        if eps is None:                       # обычный A/B-тест: всегда 50/50
            a = t % 2
        elif t < 2 or rng.random() < eps:     # исследование: случайная реклама
            a = t % 2 if t < 2 else int(rng.integers(2))
        else:                                 # использование: лучшая по оценке
            a = int(np.argmax(clicks / counts))
        click = rng.random() < CLICK_RATE[a]
        counts[a] += 1
        clicks[a] += click
        total += click
    return total


eps_list = [None] + [float(x) for x in sys.argv[1:]] if len(sys.argv) > 1 else [None, 0.0, 0.1]
for eps in eps_list:
    rng = np.random.default_rng(0)
    mean = np.mean([total_clicks(eps, rng) for _ in range(RUNS)])
    print("A/B 50/50" if eps is None else f"epsilon = {eps}", "->", round(float(mean), 1), "кликов из", VIEWS)
