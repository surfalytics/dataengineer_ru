"""Глава 10: проверка воспроизводимости. Один и тот же запуск дважды, потом с забытым генератором."""
import random

import gymnasium as gym
import numpy as np
import torch
from torch import nn

torch.use_deterministic_algorithms(True)
torch.set_num_threads(1)


def train(seed, python_seed=None, steps=1500):
    # Пять генераторов случайных чисел: Python, NumPy, torch, среда и свой для исследования
    random.seed(seed if python_seed is None else python_seed)
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    env = gym.make("CartPole-v1")
    obs, _ = env.reset(seed=seed)
    net = nn.Sequential(nn.Linear(4, 16), nn.ReLU(), nn.Linear(16, 2))
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    buffer, episodes = [], 0
    for _ in range(steps):
        if rng.random() < 0.1:
            action = int(rng.integers(2))
        else:
            action = int(net(torch.tensor(obs, dtype=torch.float32)).argmax())
        nxt, reward, term, trunc, _ = env.step(action)
        buffer.append((obs, action, reward, nxt, term))
        obs = nxt
        if term or trunc:
            obs, _ = env.reset()
            episodes += 1
        if len(buffer) >= 64:
            batch = random.sample(buffer, 32)  # replay buffer берёт случайные переходы из random
            s, a, r, s2, d = (np.array(x) for x in zip(*batch))
            s, s2 = torch.tensor(s, dtype=torch.float32), torch.tensor(s2, dtype=torch.float32)
            q = net(s).gather(1, torch.tensor(a).unsqueeze(1)).squeeze(1)
            with torch.no_grad():
                target = torch.tensor(r, dtype=torch.float32) + 0.99 * net(s2).max(1).values * (1 - torch.tensor(d, dtype=torch.float32))
            loss = ((q - target) ** 2).mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
    checksum = sum(p.sum().item() for p in net.parameters())
    return round(checksum, 5), episodes


print("seed=0, запуск 1:", train(0))
print("seed=0, запуск 2:", train(0))
print("seed=1:          ", train(1))
print("seed=0, но Python random с другим seed:", train(0, python_seed=99))
