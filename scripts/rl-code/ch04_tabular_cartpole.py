"""Глава 4: табличный Q-learning на CartPole после ручного дискретизирования состояния."""
import random
from collections import defaultdict

import gymnasium as gym
import numpy as np

random.seed(0)
env = gym.make("CartPole-v1")
ALPHA, GAMMA, EPS, STEPS = 0.5, 0.99, 0.05, 100_000


def discretize(obs):
    # feature engineering: берём только угол и угловую скорость, умножаем на 10 и округляем
    return int(round(obs[2] * 10)), int(round(obs[3] * 10))


Q = defaultdict(lambda: [0.0, 0.0])


def act(state, eps):
    if random.random() < eps:
        return random.randrange(2)
    q = Q[state]
    return int(q[1] > q[0])


def evaluate(episodes=10):
    e = gym.make("CartPole-v1")
    out = []
    for i in range(episodes):
        obs, _ = e.reset(seed=1000 + i)
        ret, done = 0.0, False
        while not done:
            obs, r, term, trunc, _ = e.step(act(discretize(obs), 0.0))
            ret += r
            done = term or trunc
        out.append(ret)
    return float(np.mean(out))


obs, _ = env.reset(seed=0)
s = discretize(obs)
for step in range(1, STEPS + 1):
    a = act(s, EPS)
    obs, r, term, trunc, _ = env.step(a)
    s2 = discretize(obs)
    target = r + (0.0 if term else GAMMA * max(Q[s2]))
    Q[s][a] += ALPHA * (target - Q[s][a])
    s = s2
    if term or trunc:
        obs, _ = env.reset()
        s = discretize(obs)
    if step % 25_000 == 0:
        print(f"шаг {step}: жадная политика = {evaluate()}, состояний в таблице: {len(Q)}")
