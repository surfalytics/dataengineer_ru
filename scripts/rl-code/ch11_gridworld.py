"""Глава 11: редкое вознаграждение против сглаженного, несколько seed, оценка без случайности."""
import numpy as np

N, MAX_STEPS, GAMMA, ALPHA, EPS = 10, 60, 0.99, 0.5, 0.1
MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]
GOAL = (N - 1, N - 1)


def step(s, a):
    r, c = s[0] + MOVES[a][0], s[1] + MOVES[a][1]
    return (min(max(r, 0), N - 1), min(max(c, 0), N - 1))


def dist(s):
    return abs(GOAL[0] - s[0]) + abs(GOAL[1] - s[1])


def reward(s, s2, shaped):
    r = 1.0 if s2 == GOAL else 0.0
    if shaped:  # +0,1 за шаг ближе к цели, -0,1 за шаг дальше
        r += 0.1 * (dist(s) - dist(s2))
    return r


def train(seed, shaped, episodes=40):
    rng = np.random.default_rng(seed)
    q = np.zeros((N, N, 4))
    for _ in range(episodes):
        s = (0, 0)
        for _ in range(MAX_STEPS):
            a = rng.integers(4) if rng.random() < EPS else int(np.argmax(q[s]))
            s2 = step(s, a)
            done = s2 == GOAL
            target = reward(s, s2, shaped) + (0 if done else GAMMA * q[s2].max())
            q[s][a] += ALPHA * (target - q[s][a])
            s = s2
            if done:
                break
    return q


def success_rate(q, eps, seed, n=20):
    rng = np.random.default_rng(seed + 1000)
    wins = 0
    for _ in range(n):
        s = (0, 0)
        for _ in range(MAX_STEPS):
            a = rng.integers(4) if rng.random() < eps else int(np.argmax(q[s]))
            s = step(s, a)
            if s == GOAL:
                wins += 1
                break
    return wins / n


for shaped in (False, True):
    greedy = [success_rate(train(seed, shaped), 0.0, seed) for seed in range(5)]
    noisy = [success_rate(train(seed, shaped), 0.3, seed) for seed in range(5)]
    name = "сглаженное" if shaped else "редкое    "
    print(f"{name} greedy по 5 seed: {greedy}  eps=0,3: {noisy}")
