"""Глава 3: n-шаговый SARSA и SARSA(лямбда) на «утёсе». Среда та же, что в ch03_cliff.py."""
import random

ROWS, COLS = 4, 12
START, GOAL = (3, 0), (3, 11)
MOVES = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # вверх, вправо, вниз, влево
ALPHA, GAMMA, EPS = 0.5, 1.0, 0.1
EPISODES, RUNS = 100, 100


def build_env():
    """Таблица переходов: (следующее состояние, вознаграждение, конец эпизода, упал ли)."""
    table = {}
    for r in range(ROWS):
        for c in range(COLS):
            row = []
            for dr, dc in MOVES:
                nr, nc = min(max(r + dr, 0), ROWS - 1), min(max(c + dc, 0), COLS - 1)
                if nr == 3 and 0 < nc < 11:
                    row.append((START[0] * COLS + START[1], -100.0, True, True))  # упал с утёса
                elif (nr, nc) == GOAL:
                    row.append((nr * COLS + nc, 0.0, True, False))  # цель
                else:
                    row.append((nr * COLS + nc, -1.0, False, False))
            table[r * COLS + c] = row
    return table


ENV = build_env()
S0 = START[0] * COLS + START[1]


def best(q, rng):
    m = max(q)
    return rng.choice([i for i, v in enumerate(q) if v == m])  # ничьи разрешаем случайно


def act(q, rng):
    return rng.randrange(4) if rng.random() < EPS else best(q, rng)


def nstep_sarsa(n, seed):
    rng = random.Random(seed)
    Q = [[0.0] * 4 for _ in range(len(ENV))]
    out = []
    for _ in range(EPISODES):
        S, A, R = [S0], [act(Q[S0], rng)], [0.0]
        T, t = 10 ** 9, 0
        while True:
            if t < T:
                s2, r, done, _ = ENV[S[t]][A[t]]
                R.append(r)
                S.append(s2)
                if done:
                    T = t + 1
                else:
                    A.append(act(Q[s2], rng))
            tau = t - n + 1
            if tau >= 0:
                G = sum(GAMMA ** (i - tau - 1) * R[i] for i in range(tau + 1, min(tau + n, T) + 1))
                if tau + n < T:
                    G += GAMMA ** n * Q[S[tau + n]][A[tau + n]]
                Q[S[tau]][A[tau]] += ALPHA * (G - Q[S[tau]][A[tau]])
            if tau == T - 1:
                break
            t += 1
        out.append(sum(R))
    return out


def sarsa_lambda(lam, seed):
    rng = random.Random(seed)
    Q = [[0.0] * 4 for _ in range(len(ENV))]
    out = []
    for _ in range(EPISODES):
        s, a, total, z = S0, None, 0.0, {}
        a = act(Q[s], rng)
        while True:
            s2, r, done, _ = ENV[s][a]
            total += r
            a2 = None if done else act(Q[s2], rng)
            delta = r + (0.0 if done else GAMMA * Q[s2][a2]) - Q[s][a]
            z[(s, a)] = z.get((s, a), 0.0) + 1.0  # накапливающийся след
            for (ss, aa), val in list(z.items()):
                Q[ss][aa] += ALPHA * delta * val
                z[(ss, aa)] = GAMMA * lam * val
            if done:
                break
            s, a = s2, a2
        out.append(total)
    return out


def avg(runs, lo, hi):
    return sum(sum(r[lo:hi]) / (hi - lo) for r in runs) / len(runs)


if __name__ == "__main__":
    rows = [(f"SARSA, n = {n}", [nstep_sarsa(n, s) for s in range(RUNS)]) for n in (1, 2, 4)]
    rows += [(f"SARSA(λ), λ = {lam}", [sarsa_lambda(lam, s) for s in range(RUNS)]) for lam in (0.5, 0.9)]
    for name, runs in rows:
        print(f"{name:20} эпизоды 1-50: {avg(runs, 0, 50):7.1f}   эпизоды 51-100: {avg(runs, 50, 100):7.1f}")
