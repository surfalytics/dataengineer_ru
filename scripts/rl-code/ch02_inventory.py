import numpy as np

P_SALE, NONE, RESTOCK = 0.7, 0, 1


def matrix(a):
    """Строка s: вероятности следующего состояния (на складе 0, 1 или 2 штуки)."""
    m = np.zeros((3, 3))
    for s in range(3):
        if a == RESTOCK and s == 2:
            m[s, 2] = 1                        # заказ при полном складе запрещён
            continue
        have = s + (a == RESTOCK)              # запас после заказа
        if have == 0:
            m[s, 0] = 1                        # продавать нечего
        else:
            m[s, have - 1] += P_SALE           # продажа: запас минус 1
            m[s, have] += 1 - P_SALE           # продажи нет
    return m


for a, name in [(NONE, "none"), (RESTOCK, "restock")]:
    print(name, matrix(a).round(2).tolist(), "суммы строк:", matrix(a).sum(axis=1).tolist())


def simulate(policy, days=1000, seed=0):
    rng = np.random.default_rng(seed)
    s, total, stock = 1, 0, 0
    for _ in range(days):
        a = NONE if s == 2 else policy(s, rng)
        have = s + (a == RESTOCK)
        sale = have > 0 and rng.random() < P_SALE
        total += sale
        s = have - sale
        stock += s
    return total, stock / days


policies = {
    "всегда заказывать": lambda s, rng: RESTOCK,
    "заказывать при 0": lambda s, rng: RESTOCK if s == 0 else NONE,
    "заказывать случайно": lambda s, rng: RESTOCK if rng.random() < 0.5 else NONE,
}
for name, pol in policies.items():
    total, avg_stock = simulate(pol)
    print(f"{name:20s} продаж за 1000 дней: {total}, доля дней с продажей: {total / 1000:.3f}, средний запас: {avg_stock:.2f}")
