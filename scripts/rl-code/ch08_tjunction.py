"""Глава 8: T-развилка с тупиком и belief state."""
import random

rng = random.Random(0)


def attempts(policy, episodes=2000, limit=10):
    """Среднее число попыток и доля эпизодов, где выход найден за limit попыток."""
    total, solved = 0, 0
    for _ in range(episodes):
        dead_end = rng.randint(0, 1)  # 0 = тупик слева, 1 = справа; агент не знает
        tried = []                    # память текущего эпизода
        for n in range(1, limit + 1):
            a = policy(tried)
            if a != dead_end:         # выбрали проход
                solved += 1
                break
            tried.append(a)           # упёрлись в тупик, возвращаемся
        total += n
    return round(total / episodes, 2), solved / episodes


always_left = lambda tried: 0
coin = lambda tried: rng.randint(0, 1)
with_memory = lambda tried: 0 if 0 not in tried else 1

for name, p in [("всегда влево", always_left), ("монетка", coin), ("с памятью", with_memory)]:
    mean_tries, share = attempts(p)
    print(f"{name:13s} попыток: {mean_tries}, выход найден: {share:.2f}")

# belief state: датчик называет сторону тупика и ошибается в 20% случаев
belief = {"слева": 0.5, "справа": 0.5}
for obs in ["слева", "слева", "справа"]:
    like = {s: (0.8 if s == obs else 0.2) for s in belief}
    norm = sum(like[s] * belief[s] for s in belief)
    belief = {s: like[s] * belief[s] / norm for s in belief}
    print(f"датчик: {obs:7s} -> P(тупик слева) = {belief['слева']:.3f}")
