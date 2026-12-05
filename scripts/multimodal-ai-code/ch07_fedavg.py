"""Глава 7: Federated Averaging с учётом modality и безопасные ворота. Запуск: python3 -I ch07_fedavg.py"""
import numpy as np

rng = np.random.default_rng(5)
TRUE_W = np.array([2.0, -1.0])        # вес признака "изображение" и признака "почва"


def make(n, has_soil):
    X = rng.normal(0, 1, (n, 2))
    y = X @ TRUE_W + rng.normal(0, 0.1, n)
    if not has_soil:
        X[:, 1] = 0.0                  # у этого устройства нет датчика почвы
    return X, y


def local_sgd(w, X, y, steps=60, lr=0.05):
    w = w.copy()
    for _ in range(steps):
        w -= lr * 2 * X.T @ (X @ w - y) / len(y)
    return w


devices = [  # имя, число записей, есть ли почва, на сколько раундов отстаёт
    dict(name="Jetson_A", n=400, soil=True, stale=0),
    dict(name="Jetson_B", n=200, soil=True, stale=2),
    dict(name="Jetson_C", n=300, soil=False, stale=0),
]
global_w = np.zeros(2)
Xv, yv = make(500, True)               # общий контрольный набор
mse = lambda w: float(np.mean((Xv @ w - yv) ** 2))

updates = []
for d in devices:
    X, y = make(d["n"], d["soil"])
    d["w"] = local_sgd(global_w, X, y)
    print(f"{d['name']}: w={np.round(d['w'], 2)}")

# Наивно: вес = число записей. Модель Jetson_C тянет вес почвы к нулю.
naive = sum(d["n"] * d["w"] for d in devices) / sum(d["n"] for d in devices)
# Аккуратно: вес = записи / (1 + отставание), отдельно для каждого признака. Нет почвы: не голосуем.
modal = np.zeros(2)
for j in range(2):
    ws = [d["n"] / (1 + d["stale"]) * (1.0 if (j == 0 or d["soil"]) else 0.0) for d in devices]
    modal[j] = sum(w * d["w"][j] for w, d in zip(ws, devices)) / sum(ws)

print(f"базовая модель: mse={mse(global_w):.3f}")
for name, cand in (("наивный FedAvg", naive), ("с учётом modality и отставания", modal)):
    ok = mse(cand) < mse(global_w) and mse(cand) < 0.05   # ворота: лучше базы и ниже порога
    print(f"{name}: w={np.round(cand, 2)}, mse={mse(cand):.3f} -> {'deploy OTA' if ok else 'rollback'}")
