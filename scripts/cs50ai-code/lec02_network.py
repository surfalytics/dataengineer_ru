"""Байесовская сеть «успею ли я на встречу»: совместная вероятность и вывод перебором."""
from itertools import product

ORDER = ["rain", "maintenance", "train", "appointment"]  # родители стоят раньше детей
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


def dist(var, s):
    """Распределение узла при заданных значениях его родителей (они лежат в s)."""
    if var == "rain":
        return rain_p
    if var == "maintenance":
        return maint_p[s["rain"]]
    if var == "train":
        return train_p[(s["rain"], s["maintenance"])]
    return appt_p[s["train"]]


def joint(s):
    """Совместная вероятность: произведение P(узел | родители) по всем узлам."""
    p = 1.0
    for var in ORDER:
        p *= dist(var, s)[s[var]]
    return p


worlds = [dict(zip(ORDER, vals)) for vals in product(*(VALUES[v] for v in ORDER))]


def query(var, evidence):
    """Вывод перебором: суммируем по скрытым переменным, потом нормируем."""
    totals = {v: 0.0 for v in VALUES[var]}
    for w in worlds:
        if all(w[k] == v for k, v in evidence.items()):
            totals[w[var]] += joint(w)
    alpha = 1 / sum(totals.values())
    return {v: round(alpha * p, 3) for v, p in totals.items()}


print("миров:", len(worlds), " сумма вероятностей:", round(sum(joint(w) for w in worlds), 6))
best = {"rain": "none", "maintenance": "no", "train": "on time", "appointment": "attend"}
print("всё хорошо, P =", round(joint(best), 4))
print("поезд вовремя, но встречу пропустил, P =", round(joint({**best, "appointment": "miss"}), 4))

print("\nP(встреча | лёгкий дождь, ремонта нет) =", query("appointment", {"rain": "light", "maintenance": "no"}))

print("\nПоезд опоздал:")
for var in ["rain", "maintenance", "appointment"]:
    print(" ", var, query(var, {"train": "delayed"}))

print("\nПоезд опоздал и дождь сильный:")
for var in ["maintenance", "appointment"]:
    print(" ", var, query(var, {"train": "delayed", "rain": "heavy"}))
