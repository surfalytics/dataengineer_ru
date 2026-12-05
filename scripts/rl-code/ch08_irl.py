"""Глава 8: обратное RL на сетке 3x3: подбираем вознаграждение, чтобы повторить эксперта."""
import numpy as np

N, GOAL, GAMMA, LR = 3, 8, 0.9, 0.1
MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # вверх, вниз, влево, вправо
expert = [0, 1, 2, 5, 8]                     # путь эксперта: верхний ряд, потом правый столбец


def step(s, a):
    r, c = divmod(s, N)
    r, c = min(max(r + MOVES[a][0], 0), N - 1), min(max(c + MOVES[a][1], 0), N - 1)
    return r * N + c


def learner_path(reward):
    v = np.zeros(N * N)
    for _ in range(50):                       # value iteration
        v = np.array([0.0 if s == GOAL else max(reward[step(s, a)] + GAMMA * v[step(s, a)] for a in range(4))
                      for s in range(N * N)])
    path = [0]
    while path[-1] != GOAL and len(path) < 9:
        s = path[-1]
        path.append(step(s, int(np.argmax([reward[step(s, a)] + GAMMA * v[step(s, a)] for a in range(4)]))))
    return path


reward = np.zeros(N * N)
for it in range(60):
    path = learner_path(reward)
    if it in (0, 1, 2) or path == expert:
        print(f"шаг {it}: путь агента {path}")
    if path == expert:
        break
    for s in expert:
        reward[s] += LR
    for s in path:
        reward[s] -= LR                       # где агент бывает чаще эксперта, вознаграждение падает
print(np.round(reward.reshape(N, N), 1))
