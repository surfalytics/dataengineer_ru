"""Глава 5: градиент логарифма softmax-политики. Формула против конечных разностей и против autograd."""
import numpy as np
import torch

torch.set_num_threads(1)
torch.use_deterministic_algorithms(True)

s = np.array([0.5, -1.0, 2.0])          # состояние: три признака
theta = np.array([[0.1, 0.2, -0.1],     # веса действия 0
                  [-0.3, 0.1, 0.2]])    # веса действия 1
a = 1                                   # выбранное действие


def policy(theta):
    z = theta @ s
    e = np.exp(z - z.max())
    return e / e.sum()


# 1) формула: для строки b градиент равен (1[a=b] - pi_b) * s
pi = policy(theta)
formula = np.array([((a == b) - pi[b]) * s for b in range(2)])

# 2) конечные разности
h = 1e-6
numeric = np.zeros_like(theta)
for i in range(theta.shape[0]):
    for j in range(theta.shape[1]):
        tp, tm = theta.copy(), theta.copy()
        tp[i, j] += h
        tm[i, j] -= h
        numeric[i, j] = (np.log(policy(tp)[a]) - np.log(policy(tm)[a])) / (2 * h)

# 3) autograd в PyTorch
t = torch.tensor(theta, requires_grad=True)
logp = torch.log_softmax(t @ torch.tensor(s), dim=0)[a]
logp.backward()
auto = t.grad.numpy()

print("pi =", np.round(pi, 3))
print("формула:\n", np.round(formula, 3))
print("макс. разница с конечными разностями:", float(np.abs(formula - numeric).max()) < 1e-6)
print("макс. разница с autograd:", float(np.abs(formula - auto).max()) < 1e-9)
