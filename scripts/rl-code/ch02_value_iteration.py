def value_iteration(P, gamma, theta=1e-9):
    """P[s][a] — список (вероятность, следующее состояние, вознаграждение)."""
    V = {s2: 0.0 for acts in P.values() for outs in acts.values() for _, s2, _ in outs}
    V.update({s: 0.0 for s in P})
    q = lambda s, a: sum(p * (r + gamma * V[s2]) for p, s2, r in P[s][a])
    sweeps = 0
    while True:
        delta = 0.0
        for s in P:                                  # шаги 4-7 алгоритма 2-4
            v = V[s]
            V[s] = max(q(s, a) for a in P[s])
            delta = max(delta, abs(v - V[s]))
        sweeps += 1
        if delta < theta:
            break
    return V, {s: max(P[s], key=lambda a: round(q(s, a), 6)) for s in P}, sweeps


# 1. Пример со льдом: все V = 0, смотрим на один шаг
print("ценность 'down':", 1.0 * 0, " ценность 'up':", round(0.2 * -1 + 0.8 * 1, 2))

# 2. Пять клеток: 0 — обрыв, 5 — цель, γ = 0,9
line = {s: {"left": [(1.0, s - 1, 0)], "right": [(1.0, s + 1, 5 if s == 4 else 0)]}
        for s in range(1, 5)}
V, pi, n = value_iteration(line, 0.9)
print("V клеток 1-4:", [round(V[s], 3) for s in range(1, 5)], pi, f"обходов: {n}")


# 3. Склад: заказ стоит cost, продажа даёт +1, γ = 0,9
def inventory(cost, p_sale=0.7):
    P = {}
    for s in range(3):
        P[s] = {}
        for a in ("none", "restock"):
            if a == "restock" and s == 2:
                continue
            have = s + (a == "restock")
            c = cost if a == "restock" else 0.0
            P[s][a] = [(1.0, 0, -c)] if have == 0 else [
                (p_sale, have - 1, 1 - c), (1 - p_sale, have, -c)]
    return P


for cost in (0.0, 0.5, 1.0):
    V, pi, n = value_iteration(inventory(cost), 0.9)
    print(f"цена заказа {cost}: политика {pi}, V = {[round(V[s], 2) for s in range(3)]}")
