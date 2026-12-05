"""Глава 11: MountainCar. Случайная политика против простого правила."""
import gymnasium as gym

env = gym.make("MountainCar-v0")


def run(policy, n_episodes=20):
    reached, steps_to_goal = 0, []
    for ep in range(n_episodes):
        obs, info = env.reset(seed=ep)
        for t in range(1, 201):
            obs, reward, terminated, truncated, info = env.step(policy(obs))
            if terminated or truncated:
                break
        if terminated:  # терминальное состояние: машина доехала до флага
            reached += 1
            steps_to_goal.append(t)
    return reached, steps_to_goal


env.action_space.seed(0)
random_policy = lambda obs: env.action_space.sample()
# правило: жмём в сторону, куда машина уже движется (раскачиваем её)
swing_policy = lambda obs: 2 if obs[1] >= 0 else 0

for name, pol in [("случайная", random_policy), ("раскачка", swing_policy)]:
    reached, steps = run(pol)
    mean_steps = sum(steps) / len(steps) if steps else None
    print(f"{name}: дошла до флага {reached} из 20, шагов в среднем: {mean_steps}")
