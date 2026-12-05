"""Глава 10: безопасный RL. Cliff walking: штраф за обрыв против внешнего фильтра безопасных действий."""
import numpy as np

ROWS, COLS = 4, 12
START, GOAL = (3, 0), (3, 11)
CLIFF = {(3, c) for c in range(1, 11)}
MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # вверх, вниз, влево, вправо


def move(pos, a):
    r = min(max(pos[0] + MOVES[a][0], 0), ROWS - 1)
    c = min(max(pos[1] + MOVES[a][1], 0), COLS - 1)
    return (r, c)


def allowed(pos, use_filter):
    """Фильтр безопасности: оставляет только действия, которые не ведут в обрыв."""
    acts = [a for a in range(4) if not use_filter or move(pos, a) not in CLIFF]
    return acts


def train(use_filter, seed=0, episodes=300, eps=0.1, alpha=0.5):
    rng = np.random.default_rng(seed)
    q = np.zeros((ROWS, COLS, 4))
    falls = 0
    for _ in range(episodes):
        pos = START
        for _ in range(200):
            acts = allowed(pos, use_filter)  # внешний фильтр сужает выбор до безопасных действий
            a = int(rng.choice(acts)) if rng.random() < eps else max(acts, key=lambda x: q[pos][x])
            nxt = move(pos, a)
            if nxt in CLIFF:
                falls, reward, target_state = falls + 1, -100.0, START
            else:
                reward, target_state = -1.0, nxt
            done = nxt == GOAL
            best_next = 0.0 if done else max(q[target_state][x] for x in allowed(target_state, use_filter))  # максимум только по безопасным действиям
            q[pos][a] += alpha * (reward + best_next - q[pos][a])
            pos = target_state
            if done:
                break
    return q, falls


def greedy_path(q, use_filter):
    pos, steps = START, 0
    while pos != GOAL and steps < 50:
        acts = allowed(pos, use_filter)
        pos, steps = move(pos, max(acts, key=lambda x: q[pos][x])), steps + 1
    return steps if pos == GOAL else None


for use_filter in (False, True):
    q, falls = train(use_filter)
    name = "с фильтром" if use_filter else "только штраф"
    print(f"{name:13s}: падений в обрыв за обучение = {falls:3d}, шагов по жадной политике = {greedy_path(q, use_filter)}")
