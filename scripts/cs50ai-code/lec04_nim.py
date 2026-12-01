# Q-learning в игре Nim: кучки 1, 3, 5, 7; кто берёт последний предмет, проигрывает
import random

rng = random.Random(0)
START = (1, 3, 5, 7)
alpha, eps = 0.5, 0.1
Q = {}


def actions(piles):
    return [(i, n) for i, p in enumerate(piles) for n in range(1, p + 1)]


def q(state, action):
    return Q.get((state, action), 0.0)


def choose(state, epsilon):
    acts = actions(state)
    if rng.random() < epsilon:
        return rng.choice(acts)
    best = max(q(state, a) for a in acts)
    return rng.choice([a for a in acts if q(state, a) == best])


def move(state, action):
    piles = list(state)
    piles[action[0]] -= action[1]
    return tuple(piles)


def update(state, action, new_state, reward):
    acts = actions(new_state)
    future = max((q(new_state, a) for a in acts), default=0.0)
    old = q(state, action)
    Q[(state, action)] = old + alpha * (reward + future - old)


def train_game():
    state, player, last = START, 0, {0: None, 1: None}
    while True:
        if last[player]:                       # прошлый ход этого игрока: награды пока нет
            update(*last[player], state, 0)
        action = choose(state, eps)
        last[player] = (state, action)
        new = move(state, action)
        if sum(new) == 0:                      # взял последний предмет: проиграл
            update(state, action, new, -1)
            update(*last[1 - player], new, +1)  # соперник выиграл
            return
        state, player = new, 1 - player


def win_rate(games=2000):
    # ИИ (без случайных ходов) против игрока, который ходит случайно
    wins = 0
    for g in range(games):
        state, player, ai = START, 0, g % 2    # ИИ ходит то первым, то вторым
        while True:
            action = choose(state, 0.0) if player == ai else rng.choice(actions(state))
            state = move(state, action)
            if sum(state) == 0:
                wins += player != ai           # кто взял последний, тот проиграл
                break
            player = 1 - player
    return wins / games


print("до обучения: ИИ выигрывает", f"{win_rate():.0%}")
for _ in range(10000):
    train_game()
print("после 10 000 игр с самим собой:", f"{win_rate():.0%}")
print("записей в таблице Q:", len(Q))
