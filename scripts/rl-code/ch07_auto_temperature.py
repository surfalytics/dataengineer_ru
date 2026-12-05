"""Глава 7: автоподбор температуры SAC (уравнение 7-7) на одном числе: энтропия политики против цели."""
import math
import torch

torch.manual_seed(0)
torch.use_deterministic_algorithms(True)
torch.set_num_threads(1)

TARGET = -1.0   # цель: минус число действий; у нас одно действие


def run(sigma, steps=60):
    log_alpha = torch.zeros(1, requires_grad=True)          # alpha = exp(log_alpha) = 1.0
    opt = torch.optim.Adam([log_alpha], lr=0.05)
    dist = torch.distributions.Normal(0.0, sigma)             # политика: нормальное распределение
    for _ in range(steps):
        logp = dist.log_prob(dist.sample((256,))).detach()    # log pi(a|s) для выборки действий
        loss = -(log_alpha.exp() * (logp + TARGET)).mean()    # J_alpha = E[-alpha*log pi - alpha*H_target]
        opt.zero_grad()
        loss.backward()
        opt.step()
    return dist.entropy().item(), log_alpha.exp().item()


for sigma in [1.0, 0.05]:
    h, alpha = run(sigma)
    side = "выше цели -> alpha падает" if h > TARGET else "ниже цели -> alpha растёт"
    print(f"sigma={sigma:<5} энтропия={h:+.2f}  цель={TARGET:+.1f}  alpha после 60 шагов={alpha:.2f}  ({side})")
