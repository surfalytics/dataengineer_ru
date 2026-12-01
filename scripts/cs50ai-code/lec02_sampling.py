"""Приближённый вывод: выборка с отклонением и взвешивание по правдоподобию (та же сеть)."""
import random
from collections import Counter
from itertools import product

ORDER = ["rain", "maintenance", "train", "appointment"]
VALUES = {"rain": ["none", "light", "heavy"], "maintenance": ["yes", "no"],
          "train": ["on time", "delayed"], "appointment": ["attend", "miss"]}
rain_p = {"none": 0.7, "light": 0.2, "heavy": 0.1}
maint_p = {"none": {"yes": 0.4, "no": 0.6}, "light": {"yes": 0.2, "no": 0.8},
           "heavy": {"yes": 0.1, "no": 0.9}}
train_p = {("none", "yes"): {"on time": 0.8, "delayed": 0.2},
           ("none", "no"): {"on time": 0.9, "delayed": 0.1},
           ("light", "yes"): {"on time": 0.6, "delayed": 0.4},
           ("light", "no"): {"on time": 0.7, "delayed": 0.3},
           ("heavy", "yes"): {"on time": 0.4, "delayed": 0.6},
           ("heavy", "no"): {"on time": 0.5, "delayed": 0.5}}
appt_p = {"on time": {"attend": 0.9, "miss": 0.1}, "delayed": {"attend": 0.6, "miss": 0.4}}
rng = random.Random(2)  # фиксированное зерно: вывод всегда один и тот же


def dist(var, s):
    if var == "rain":
        return rain_p
    if var == "maintenance":
        return maint_p[s["rain"]]
    if var == "train":
        return train_p[(s["rain"], s["maintenance"])]
    return appt_p[s["train"]]


def pick(d):
    """Выбираем значение случайно по распределению d."""
    r, acc = rng.random(), 0.0
    for value, p in d.items():
        acc += p
        if r < acc:
            return value
    return value


def weighted_sample(evidence):
    """Один проход по сети. Узлы-свидетельства фиксируем и умножаем вес на их вероятность."""
    s, weight = {}, 1.0
    for var in ORDER:
        d = dist(var, s)
        if var in evidence:
            s[var] = evidence[var]
            weight *= d[evidence[var]]
        else:
            s[var] = pick(d)
    return s, weight


def exact(var, evidence):
    totals = {v: 0.0 for v in VALUES[var]}
    for vals in product(*(VALUES[v] for v in ORDER)):
        w = dict(zip(ORDER, vals))
        if all(w[k] == v for k, v in evidence.items()):
            p = 1.0
            for x in ORDER:
                p *= dist(x, w)[w[x]]
            totals[w[var]] += p
    z = sum(totals.values())
    return {v: round(p / z, 3) for v, p in totals.items()}


def rejection(var, evidence, n):
    """Берём обычные выборки и выбрасываем те, что не совпали со свидетельством."""
    kept = Counter()
    for _ in range(n):
        s, _w = weighted_sample({})
        if all(s[k] == v for k, v in evidence.items()):
            kept[s[var]] += 1
    total = sum(kept.values())
    return {v: round(kept[v] / total, 3) for v in VALUES[var]}, total


def weighting(var, evidence, n):
    """Не выбрасываем ничего: у каждой выборки свой вес."""
    sums = Counter()
    for _ in range(n):
        s, w = weighted_sample(evidence)
        sums[s[var]] += w
    total = sum(sums.values())
    return {v: round(sums[v] / total, 3) for v in VALUES[var]}


N = 10000
for var, ev in [("appointment", {"train": "delayed"}),
                ("rain", {"train": "on time"}),
                ("appointment", {"rain": "heavy", "maintenance": "yes", "train": "delayed"})]:
    print("запрос:", var, "при", ev)
    print("  точно:           ", exact(var, ev))
    d, kept = rejection(var, ev, N)
    print("  с отклонением:   ", d, "- осталось выборок:", kept, "из", N)
    print("  с весами:        ", weighting(var, ev, N), "- использовано выборок:", N)
