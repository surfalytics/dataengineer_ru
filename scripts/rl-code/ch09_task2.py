import numpy as np

def softmax(values, temperature):
    z = np.asarray(values) / temperature
    z = z - z.max()                  # чтобы exp не переполнялся
    p = np.exp(z)
    return p / p.sum()

q = np.array([2.0, 1.0, 0.5])
advantage = q - q.mean()             # преимущество вместо сырых значений
for t in (0.1, 1.0, 10.0):
    print(f"temperature={t:>4}:", np.round(softmax(advantage, t), 3))
