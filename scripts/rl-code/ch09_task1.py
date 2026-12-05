import gymnasium as gym
import numpy as np

edges = [np.linspace(-2.4, 2.4, 5), np.linspace(-3, 3, 5),
         np.linspace(-0.21, 0.21, 7), np.linspace(-3, 3, 5)]

def to_state(obs):
    """Превращает наблюдение CartPole в одно целое число."""
    idx = [int(np.digitize(v, e)) for v, e in zip(obs, edges)]
    state = 0
    for i, e in zip(idx, edges):
        state = state * (len(e) + 1) + i
    return state

env = gym.make("CartPole-v1")
rng = np.random.default_rng(0)
seen = set()
for ep in range(20):
    obs, _ = env.reset(seed=ep)
    done = False
    while not done:
        seen.add(to_state(obs))
        obs, _, term, trunc, _ = env.step(int(rng.integers(2)))
        done = term or trunc
print("разных состояний:", len(seen), "из", 6 * 6 * 8 * 6)
