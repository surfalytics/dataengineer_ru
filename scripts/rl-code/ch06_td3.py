"""Глава 6: DDPG и TD3 на Pendulum. Одни и те же сети и данные, разные правила обучения."""
import gymnasium as gym
import numpy as np
import torch
import torch.nn as nn

torch.use_deterministic_algorithms(True)
torch.set_num_threads(1)


def mlp(n_in, n_out):
    return nn.Sequential(nn.Linear(n_in, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, n_out))


def run(td3, total_steps=6000, start=1000, batch=64, gamma=0.99, tau=0.005, delay=2, seed=0):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    env = gym.make("Pendulum-v1")
    scale = 2.0                                                     # действие лежит в [-2, 2]
    actor = mlp(3, 1)
    critics = [mlp(4, 1) for _ in range(2 if td3 else 1)]
    actor_t = mlp(3, 1); actor_t.load_state_dict(actor.state_dict())
    critics_t = [mlp(4, 1) for _ in critics]
    for c, ct in zip(critics, critics_t):
        ct.load_state_dict(c.state_dict())
    opt_a = torch.optim.Adam(actor.parameters(), lr=1e-3)
    opt_c = torch.optim.Adam([p for c in critics for p in c.parameters()], lr=1e-3)
    act = lambda net, s: torch.tanh(net(s)) * scale
    buf = []
    obs, _ = env.reset(seed=seed)
    for t in range(total_steps):
        if t < start:
            a = rng.uniform(-scale, scale, 1)                       # сначала случайные действия
        else:
            with torch.no_grad():
                a = act(actor, torch.tensor(obs, dtype=torch.float32)).numpy()
            a = np.clip(a + rng.normal(0, 0.2 * scale, 1), -scale, scale)   # шум для исследования
        obs2, r, term, trunc, _ = env.step(a)
        buf.append((obs, a, r, obs2, float(term)))
        obs = env.reset()[0] if (term or trunc) else obs2
        if t < start:
            continue
        b = [buf[i] for i in rng.integers(0, len(buf), batch)]      # случайный мини-пакет из replay buffer
        s, a_, r_, s2, d = (torch.tensor(np.array(x), dtype=torch.float32) for x in zip(*b))
        r_, d = r_.unsqueeze(1), d.unsqueeze(1)
        with torch.no_grad():
            a2 = act(actor_t, s2)
            if td3:                                                 # сглаживание целевой политики
                a2 = (a2 + (torch.randn_like(a2) * 0.2 * scale).clamp(-0.5 * scale, 0.5 * scale)).clamp(-scale, scale)
            q_next = torch.min(torch.stack([ct(torch.cat([s2, a2], 1)) for ct in critics_t]), dim=0).values
            y = r_ + gamma * (1 - d) * q_next                       # цель: минимум из двух критиков (в DDPG критик один)
        loss_c = sum(((c(torch.cat([s, a_], 1)) - y) ** 2).mean() for c in critics)
        opt_c.zero_grad(); loss_c.backward(); opt_c.step()
        if not td3 or t % delay == 0:                               # отложенное обновление политики
            loss_a = -critics[0](torch.cat([s, act(actor, s)], 1)).mean()
            opt_a.zero_grad(); loss_a.backward(); opt_a.step()
            with torch.no_grad():                                   # медленное копирование весов в целевые сети
                for net, net_t in [(actor, actor_t)] + list(zip(critics, critics_t)):
                    for p, pt in zip(net.parameters(), net_t.parameters()):
                        pt.mul_(1 - tau).add_(tau * p)
    returns = []
    for ep in range(5):                                             # оценка без шума
        o, _ = env.reset(seed=1000 + ep)
        total, done = 0.0, False
        while not done:
            with torch.no_grad():
                a = act(actor, torch.tensor(o, dtype=torch.float32)).numpy()
            o, r, term, trunc, _ = env.step(a)
            total += r
            done = term or trunc
        returns.append(total)
    return float(np.mean(returns))


for name, flag in (("DDPG", False), ("TD3", True)):
    scores = [run(td3=flag, seed=seed) for seed in (0, 1, 2)]       # три запуска с разными seed
    print(name, "return по запускам:", [round(x) for x in scores], "среднее:", round(float(np.mean(scores))))
