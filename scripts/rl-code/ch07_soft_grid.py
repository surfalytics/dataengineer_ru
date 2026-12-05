"""Глава 7: epsilon-greedy Q-learning против soft Q-learning на сетке 7x7 с цифрами.
Цель в правом верхнем углу, старт в центре, 8 направлений, награда 1 только в цели, до 100 шагов."""
import numpy as np

N, GOAL, START, GAMMA, LR, EPISODES, MAX_STEPS = 7, (0, 6), (3, 3), 0.95, 0.1, 500, 100
ACTS = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]


def step(s, a):
    r = min(max(s[0] + ACTS[a][0], 0), N - 1)
    c = min(max(s[1] + ACTS[a][1], 0), N - 1)
    ns = (r, c)
    return ns, (1.0 if ns == GOAL else 0.0), ns == GOAL


def logsumexp_t(q, t):
    z = q / t
    m = z.max()
    return t * (m + np.log(np.exp(z - m).sum()))


def train(mode, temp_start=0.05, temp_end=None, seed=0):
    rng = np.random.default_rng(seed)
    Q = np.zeros((N, N, 8))
    visits = np.zeros((N, N, 8), dtype=int)
    temp_end = temp_start if temp_end is None else temp_end
    for ep in range(EPISODES):
        # температура падает по экспоненте от temp_start к temp_end
        t = temp_start * (temp_end / temp_start) ** (ep / (EPISODES - 1))
        s = START
        for _ in range(MAX_STEPS):
            if mode == "eps":
                a = int(rng.integers(8)) if rng.random() < 0.1 else int(np.argmax(Q[s]))
            else:
                z = Q[s] / t
                p = np.exp(z - z.max())
                a = int(rng.choice(8, p=p / p.sum()))
            visits[s][a] += 1
            ns, r, done = step(s, a)
            if done:
                nxt = 0.0
            elif mode == "eps":
                nxt = Q[ns].max()
            else:
                nxt = logsumexp_t(Q[ns], t)       # мягкая ценность следующего состояния
            Q[s][a] += LR * (r + GAMMA * nxt - Q[s][a])
            s = ns
            if done:
                break
    return Q, visits


def known_cells(Q):
    """Сколько клеток (кроме цели) знают дорогу: в них есть действие с заметной ценностью."""
    q = Q.max(axis=2)
    q[GOAL] = 0
    return int((q > 0.01).sum())


def report(name, Q, visits):
    cells = int((visits.sum(axis=2) > 0).sum())
    pairs = int((visits > 0).sum())
    print(f"{name:<28} клеток {cells:>2}/48  пар (s,a) {pairs:>3}/392  "
          f"выучено {known_cells(Q):>2}  макс Q {Q.max():.2f}")


for name, kw in [("epsilon-greedy, eps=0.1", dict(mode="eps")),
                 ("soft Q, T=0.05", dict(mode="soft", temp_start=0.05)),
                 ("soft Q, T=1 (слишком горячо)", dict(mode="soft", temp_start=1.0)),
                 ("soft Q, T: 0.5 -> 0.005", dict(mode="soft", temp_start=0.5, temp_end=0.005))]:
    Q, visits = train(**kw)
    report(name, Q, visits)
