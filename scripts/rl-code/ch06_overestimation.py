"""Глава 6: почему TD3 берёт минимум из двух критиков. Истинная ценность всех действий равна 0."""
import numpy as np

rng = np.random.default_rng(0)
trials, n_actions = 20_000, 10
q1 = rng.normal(0, 1, size=(trials, n_actions))         # оценки первого критика: шум вокруг 0
q2 = rng.normal(0, 1, size=(trials, n_actions))         # оценки второго критика
best = q1.argmax(axis=1)                                # действие, которое выбирает жадная политика
rows = np.arange(trials)
single = q1[rows, best]                                 # цель по одному критику
clipped = np.minimum(q1[rows, best], q2[rows, best])    # цель по минимуму двух критиков
print("истинная ценность: 0.00")
print("цель по одному критику:", round(float(single.mean()), 2))
print("цель по минимуму двух критиков:", round(float(clipped.mean()), 2))
