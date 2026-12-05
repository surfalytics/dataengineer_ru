import numpy as np

rng = np.random.default_rng(1)
GAMMA = 1.0                      # клетки 1-4 обычные, 0 — обрыв, 5 — цель (+5)


def episode(choose, start=1):
    s, traj = start, []
    while s not in (0, 5):
        a = choose(s)                            # 0 — влево, 1 — вправо
        s2 = s + (1 if a else -1)
        traj.append((s, a, 5.0 if s2 == 5 else 0.0))
        s = s2
    return traj


def first_visit_update(Q, cnt, traj):
    """Шаги 5-10 алгоритма 2-3: идём по эпизоду с конца."""
    G = 0.0
    for t in range(len(traj) - 1, -1, -1):
        s, a, r = traj[t]
        G = GAMMA * G + r
        if all((s, a) != (x, y) for x, y, _ in traj[:t]):    # первый визит
            cnt[s, a] += 1
            Q[s, a] += (G - Q[s, a]) / cnt[s, a]             # среднее по G


# 1. Случайная политика: оцениваем Q, а из неё V
Q, cnt = np.zeros((6, 2)), np.zeros((6, 2))
for _ in range(10_000):
    first_visit_update(Q, cnt, episode(lambda s: int(rng.integers(2))))
print("Q(влево) для клеток 1-4:", Q[1:5, 0].round(2))
print("Q(вправо) для клеток 1-4:", Q[1:5, 1].round(2))
print("V = среднее Q:", Q[1:5].mean(axis=1).round(2))

# 2. On-policy MC с ε-greedy (ε = 0,2): политика учится вместе с Q
Q, cnt = np.zeros((6, 2)), np.zeros((6, 2))


def eps_greedy(s):
    if rng.random() < 0.2 or Q[s, 0] == Q[s, 1]:
        return int(rng.integers(2))
    return int(Q[s].argmax())


for _ in range(2000):
    first_visit_update(Q, cnt, episode(eps_greedy))
print("жадная политика:", ["вправо" if Q[s, 1] > Q[s, 0] else "влево" for s in range(1, 5)])
