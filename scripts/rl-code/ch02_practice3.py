GAMMA, P_SALE = 0.9, 0.7


def best_policy(cost):
    V = [0.0, 0.0, 0.0]

    def q(s, restock):
        have = s + restock
        c = cost * restock
        if have == 0:
            return -c + GAMMA * V[0]
        return (P_SALE * (1 - c + GAMMA * V[have - 1])
                + (1 - P_SALE) * (-c + GAMMA * V[have]))

    for _ in range(500):
        for s in range(3):
            V[s] = max(q(s, r) for r in ((0, 1) if s < 2 else (0,)))
    return [("restock" if s < 2 and round(q(s, 1), 6) > round(q(s, 0), 6) else "none") for s in range(3)]


for cost in (0.0, 0.5, 1.0):
    print(cost, best_policy(cost))
