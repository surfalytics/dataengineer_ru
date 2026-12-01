# Q-learning на маленькой сетке: цель G, ловушки X, старт S
import random

ROWS, COLS = 3, 4
START, GOAL = (2, 0), (0, 3)
HAZARDS = {(0, 1), (1, 1), (1, 3)}
MOVES = {"вверх": (-1, 0), "вниз": (1, 0), "влево": (0, -1), "вправо": (0, 1)}
ARROWS = {"вверх": "↑", "вниз": "↓", "влево": "←", "вправо": "→"}
ACTIONS = list(MOVES)


def step(state, action):
    # модель переходов и вознаграждения: цель +10, ловушка -10, каждый шаг -1
    r, c = state
    nr, nc = r + MOVES[action][0], c + MOVES[action][1]
    if not (0 <= nr < ROWS and 0 <= nc < COLS):
        nr, nc = r, c                      # стена: остаёмся на месте
    new = (nr, nc)
    if new == GOAL:
        return new, 10, True
    if new in HAZARDS:
        return new, -10, True
    return new, -1, False


alpha, gamma, eps = 0.5, 0.9, 0.2         # скорость обучения, дисконт, доля случайных ходов
Q = {(r, c, a): 0.0 for r in range(ROWS) for c in range(COLS) for a in ACTIONS}
rng = random.Random(0)


def best_actions(state):
    best = max(Q[(*state, a)] for a in ACTIONS)
    return [a for a in ACTIONS if Q[(*state, a)] == best]


for episode in range(500):
    s = START
    for _ in range(50):
        a = rng.choice(ACTIONS) if rng.random() < eps else rng.choice(best_actions(s))
        new, reward, done = step(s, a)
        future = 0.0 if done else max(Q[(*new, b)] for b in ACTIONS)
        old = Q[(*s, a)]
        Q[(*s, a)] = old + alpha * (reward + gamma * future - old)
        if episode == 0 and s == START:
            print(f"первое обновление: Q({s}, {a}) было {old}, стало {Q[(*s, a)]}")
        s = new
        if done:
            break

print("жадная стратегия после 500 эпизодов:")
for r in range(ROWS):
    row = ""
    for c in range(COLS):
        if (r, c) == GOAL:
            row += " G"
        elif (r, c) in HAZARDS:
            row += " X"
        else:
            row += " " + ARROWS[best_actions((r, c))[0]]
    print(row)

s, path = START, []
while s != GOAL and len(path) < 20:
    a = best_actions(s)[0]
    path.append(a)
    s = step(s, a)[0]
print("путь:", " ".join(path))
print("Q в старте:", {a: round(Q[(*START, a)], 1) for a in ACTIONS})
