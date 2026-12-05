# Редкое вознаграждение и подсказка по расстоянию до цели (глава 9)
import numpy as np

N, MAX_STEPS, EPISODES = 10, 30, 300
MOVES = [(0, 1), (0, -1), (1, 0), (-1, 0)]
GOAL = (N - 1, N - 1)

def run(mode, seed=0):
    rng = np.random.default_rng(seed)
    q = np.zeros((N, N, 4))
    first_goal, goals = None, 0
    for ep in range(EPISODES):
        s = (0, 0)
        for _ in range(MAX_STEPS):
            if rng.random() < 0.1:
                a = int(rng.integers(4))
            else:
                a = int(rng.choice(np.flatnonzero(q[s] == q[s].max())))
            nxt = (min(max(s[0] + MOVES[a][0], 0), N - 1),
                   min(max(s[1] + MOVES[a][1], 0), N - 1))
            done = nxt == GOAL
            r = 1.0 if done else 0.0
            if mode == "distance":      # подсказка: стало ближе к цели
                dist = lambda p: abs(p[0] - GOAL[0]) + abs(p[1] - GOAL[1])
                r += 0.1 * (dist(s) - dist(nxt))
            target = r + (0 if done else 0.95 * q[nxt].max())
            q[s][a] += 0.5 * (target - q[s][a])
            s = nxt
            if done:
                goals += 1
                first_goal = first_goal if first_goal is not None else ep + 1
                break
    return first_goal, goals

print(f"{'награда':<22}{'первый успех (эпизод)':>24}{'успехов из 300':>16}")
for mode, name in [("sparse", "редкая"), ("distance", "расстояние до цели")]:
    first, goals = run(mode)
    print(f"{name:<22}{str(first):>24}{goals:>16}")
