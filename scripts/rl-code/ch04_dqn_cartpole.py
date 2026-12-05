"""Глава 4: DQN на CartPole. Нейросеть вместо таблицы, experience replay, целевая сеть."""
import random
from collections import deque

import gymnasium as gym
import numpy as np
import torch
import torch.nn as nn

SEED = 0
random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)
torch.set_num_threads(1)
torch.use_deterministic_algorithms(True)

GAMMA, LR, BATCH = 0.99, 1e-3, 64
TARGET_SYNC = 200      # раз в столько шагов копируем веса в целевую сеть
BUFFER_SIZE = 10_000   # размер replay buffer
STEPS, WARMUP = 10_000, 500
EPS_START, EPS_END, EPS_DECAY = 1.0, 0.05, 3_000


def make_net():
    return nn.Sequential(nn.Linear(4, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 2))


online, target = make_net(), make_net()
target.load_state_dict(online.state_dict())
opt = torch.optim.Adam(online.parameters(), lr=LR)
buffer = deque(maxlen=BUFFER_SIZE)
env = gym.make("CartPole-v1")


def act(obs, eps):
    if random.random() < eps:
        return random.randrange(2)
    with torch.no_grad():
        return int(online(torch.tensor(obs, dtype=torch.float32)).argmax())


def train_step():
    batch = random.sample(buffer, BATCH)  # случайная выборка разрывает связь между соседними шагами
    s, a, r, s2, done = (torch.tensor(np.array(x), dtype=torch.float32) for x in zip(*batch))
    q = online(s).gather(1, a.long().unsqueeze(1)).squeeze(1)
    with torch.no_grad():
        y = r + GAMMA * (1 - done) * target(s2).max(1).values  # цель считает целевая сеть
    loss = nn.functional.mse_loss(q, y)
    opt.zero_grad()
    loss.backward()
    opt.step()


def evaluate(policy_eps, episodes=10):
    e = gym.make("CartPole-v1")
    total = []
    for i in range(episodes):
        obs, _ = e.reset(seed=1000 + i)
        ret, done = 0.0, False
        while not done:
            obs, r, term, trunc, _ = e.step(act(obs, policy_eps))
            ret += r
            done = term or trunc
        total.append(ret)
    return float(np.mean(total))


random.seed(SEED)
print("случайная политика:", evaluate(1.0))
obs, _ = env.reset(seed=SEED)
for step in range(1, STEPS + 1):
    eps = max(EPS_END, EPS_START - (EPS_START - EPS_END) * step / EPS_DECAY)
    action = act(obs, eps)
    obs2, reward, term, trunc, _ = env.step(action)
    buffer.append((obs, action, reward, obs2, float(term)))
    obs = obs2
    if term or trunc:
        obs, _ = env.reset()
    if step > WARMUP:
        train_step()
    if step % TARGET_SYNC == 0:
        target.load_state_dict(online.state_dict())
    if step % 2_500 == 0:
        print(f"шаг {step}: жадная политика, среднее за 10 эпизодов = {evaluate(0.0)}")
