# A/A-тест: сначала измеряем шум, потом сравниваем A и B
import random

rng = random.Random(7)

def success_rate(true_rate, n=500):   # доля удачных ответов на n запросах
    return sum(rng.random() < true_rate for _ in range(n)) / n

# A/A: одна и та же модель в двух потоках. Любая разница здесь — чистый шум
diffs = sorted(abs(success_rate(0.62) - success_rate(0.62)) for _ in range(200))
noise = diffs[int(0.95 * len(diffs))]
print(f"шум A/A: 95% разниц не больше {noise:.3f}")

for gain in (0.01, 0.10):             # модель B лучше на 1 и на 10 пунктов
    d = success_rate(0.62 + gain) - success_rate(0.62)
    verdict = "заметно" if abs(d) > noise else "неотличимо от шума"
    print(f"B лучше на {gain:.2f}: разница {d:.3f} -> {verdict}")
