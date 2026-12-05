"""Глава 6: PPO на модели сервопривода. Агент должен перевести сервопривод в позицию цели."""
import numpy as np
import torch
import torch.nn as nn

torch.use_deterministic_algorithms(True)
torch.set_num_threads(1)


class ServoEnv:
    """Позиция и цель лежат в [-1, 1]. Действие — желаемая позиция. Реальная позиция чуть ошибается."""

    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)

    def reset(self):
        self.pos = self.rng.uniform(-1, 1)
        self.goal = self.rng.uniform(-1, 1)
        self.t = 0
        return np.array([self.pos, self.goal], dtype=np.float32)

    def step(self, action):
        self.pos = float(np.clip(action, -1, 1)) + self.rng.normal(0, 0.02)
        self.t += 1
        dist = abs(self.pos - self.goal)
        done = dist < 0.05 or self.t >= 20
        return np.array([self.pos, self.goal], dtype=np.float32), -dist, done


def make_net(out):
    return nn.Sequential(nn.Linear(2, 16), nn.Tanh(), nn.Linear(16, out))


def train(lr, iterations=60, steps=64, eps=0.2, gamma=0.9, seed=0):
    torch.manual_seed(seed)
    env = ServoEnv(seed)
    actor, critic = make_net(1), make_net(1)
    log_std = nn.Parameter(torch.tensor(-0.7))
    opt = torch.optim.Adam(list(actor.parameters()) + list(critic.parameters()) + [log_std], lr=lr)
    obs = env.reset()
    for _ in range(iterations):
        S, A, R, D, LP = [], [], [], [], []
        for _ in range(steps):                                       # сбор опыта текущей политикой
            s = torch.tensor(obs)
            with torch.no_grad():
                dist = torch.distributions.Normal(actor(s)[0], log_std.exp())
                a = dist.sample()
            obs2, r, done = env.step(a.item())
            S.append(s); A.append(a); R.append(r); D.append(done); LP.append(dist.log_prob(a))
            obs = env.reset() if done else obs2
        S, A, LP = torch.stack(S), torch.stack(A), torch.stack(LP)
        with torch.no_grad():
            v = critic(S)[:, 0]
            ret, nxt = torch.zeros(steps), critic(torch.tensor(obs))[0].item()
            for i in reversed(range(steps)):                        # дисконтированное суммарное вознаграждение
                nxt = R[i] + gamma * nxt * (not D[i])
                ret[i] = nxt
            adv = ret - v
            adv = (adv - adv.mean()) / (adv.std() + 1e-8)
        for _ in range(4):                                          # несколько проходов по одним данным
            for idx in torch.randperm(steps).split(16):
                dist = torch.distributions.Normal(actor(S[idx])[:, 0], log_std.exp())
                ratio = (dist.log_prob(A[idx]) - LP[idx]).exp()     # r(θ) = π_новая / π_старая
                clipped = torch.clamp(ratio, 1 - eps, 1 + eps)
                loss_pi = -torch.min(ratio * adv[idx], clipped * adv[idx]).mean()
                loss_v = ((critic(S[idx])[:, 0] - ret[idx]) ** 2).mean()
                opt.zero_grad()
                (loss_pi + 0.5 * loss_v).backward()
                opt.step()
    return actor


def evaluate(actor, n=200):
    rng = np.random.default_rng(123)
    pos, goal = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n)
    x = torch.tensor(np.stack([pos, goal], 1), dtype=torch.float32)
    with torch.no_grad():
        action = actor(x)[:, 0].clamp(-1, 1).numpy()
    return float(np.abs(action - goal).mean())                      # идеал: действие равно цели


for lr in (2.5e-4, 3e-3):
    err = evaluate(train(lr))
    print(f"скорость обучения {lr}: средняя ошибка действия {err:.3f}")
