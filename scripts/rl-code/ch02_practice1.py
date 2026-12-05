rewards = [1, 0, 1, 1]
gamma = 0.9

G = 0.0
for r in reversed(rewards):          # с конца: G = r + γ·G
    G = r + gamma * G

forward = sum(gamma**k * r for k, r in enumerate(rewards))
print(round(G, 3), round(forward, 3))
assert abs(G - forward) < 1e-9
