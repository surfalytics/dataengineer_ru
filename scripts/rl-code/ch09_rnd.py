# Шумный телевизор: предсказание следующего кадра против random distillation (глава 9)
import numpy as np
import torch
import torch.nn as nn

torch.manual_seed(0)
torch.use_deterministic_algorithms(True)
torch.set_num_threads(1)

def mlp(i, o):
    return nn.Sequential(nn.Linear(i, 32), nn.Tanh(), nn.Linear(32, o))

rng = np.random.default_rng(0)
frames = torch.tensor(rng.normal(size=(5, 8)), dtype=torch.float32)   # 5 картинок на экране ТВ
room = torch.tensor(rng.normal(size=(5, 8)) + 3.0, dtype=torch.float32)  # 5 «клеток» комнаты

# 1) предсказание следующего кадра: кадр на ТВ выбирается случайно
tv_seq = torch.randint(0, 5, (300,))
pred = mlp(8, 8)
opt = torch.optim.Adam(pred.parameters(), lr=0.01)
for _ in range(300):
    cur, nxt = frames[tv_seq[:-1]], frames[tv_seq[1:]]
    loss = ((pred(cur) - nxt) ** 2).mean()
    opt.zero_grad(); loss.backward(); opt.step()
print("ошибка предсказания следующего кадра ТВ:", round(float(loss.detach()), 3))

# 2) random distillation: фиксированная случайная сеть и сеть-ученик
target, student = mlp(8, 8), mlp(8, 8)
for p in target.parameters():
    p.requires_grad_(False)
opt = torch.optim.Adam(student.parameters(), lr=0.01)
def bonus(obs):
    return ((student(obs) - target(obs)) ** 2).mean(dim=1)
def show(title):
    with torch.no_grad():
        print("%s: ТВ %.3f, комната %.3f" % (title, bonus(frames).mean(), bonus(room).mean()))
show("бонус новизны до обучения")
for _ in range(300):               # агент видит только кадры ТВ
    loss = bonus(frames).mean()
    opt.zero_grad(); loss.backward(); opt.step()
show("бонус новизны после обучения")
