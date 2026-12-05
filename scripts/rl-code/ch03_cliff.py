"""Глава 3: Q-learning, SARSA и Double Q-learning на «утёсе» (cliff walking).
Сетка 4 x 12. Старт слева внизу, цель справа внизу, между ними утёс."""
import random

ROWS, COLS = 4, 12
START, GOAL = (3, 0), (3, 11)
MOVES = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # вверх, вправо, вниз, влево
ARROWS = "^>v<"
ALPHA, GAMMA, EPS = 0.5, 1.0, 0.1
EPISODES, RUNS = 500, 30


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


def run(algo, seed):
    rng = random.Random(seed)
    Q = [[0.0] * 4 for _ in range(ROWS * COLS)]
    Q2 = [[0.0] * 4 for _ in range(ROWS * COLS)]  # вторая таблица для Double Q-learning
    rewards, falls = [], []
    for _ in range(EPISODES):
        s, total, fell = S0, 0.0, False
        a = act([x + y for x, y in zip(Q[s], Q2[s])] if algo == "double" else Q[s], rng)
        while True:
            s2, r, done, fall = ENV[s][a]
            total += r
            fell = fell or fall
            if algo == "double":
                A, B = (Q, Q2) if rng.random() < 0.5 else (Q2, Q)
                target = r if done else r + GAMMA * B[s2][best(A[s2], rng)]
                A[s][a] += ALPHA * (target - A[s][a])
                a2 = act([x + y for x, y in zip(Q[s2], Q2[s2])], rng)
            elif algo == "sarsa":
                a2 = act(Q[s2], rng)
                target = r if done else r + GAMMA * Q[s2][a2]
                Q[s][a] += ALPHA * (target - Q[s][a])
            else:  # q-learning: берём лучшее действие следующего состояния
                a2 = act(Q[s2], rng)
                target = r if done else r + GAMMA * max(Q[s2])
                Q[s][a] += ALPHA * (target - Q[s][a])
            if done:
                break
            s, a = s2, a2
        rewards.append(total)
        falls.append(fell)
    if algo == "double":
        Q = [[x + y for x, y in zip(Q[i], Q2[i])] for i in range(ROWS * COLS)]
    return rewards, falls, Q


def show_policy(Q):
    for r in range(ROWS):
        line = ""
        for c in range(COLS):
            if (r, c) == GOAL:
                line += "G"
            elif r == 3 and 0 < c < 11:
                line += "#"
            else:
                q = Q[r * COLS + c]
                line += ARROWS[q.index(max(q))]
        print("   ", line)


if __name__ == "__main__":
    names = {"q": "Q-learning", "sarsa": "SARSA", "double": "Double Q-learning"}
    for algo in ("q", "sarsa", "double"):
        results = [run(algo, seed) for seed in range(RUNS)]
        mean = lambda xs: sum(xs) / len(xs)
        first = mean([res[0][0] for res in results])
        fifth = mean([res[0][4] for res in results])
        last100 = mean([mean(res[0][-100:]) for res in results])
        fall100 = mean([sum(res[1][-100:]) for res in results])
        print(f"{names[algo]:18} эпизод 1: {first:7.1f}  эпизод 5: {fifth:7.1f}  "
              f"последние 100: {last100:6.1f}  падений из 100: {fall100:5.1f}")
    for algo in ("q", "sarsa"):
        print(f"Жадная политика {names[algo]} (запуск 0):")
        show_policy(run(algo, 0)[2])
