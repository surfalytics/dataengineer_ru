"""Глава 6: кэш в три уровня (edge, hot, persistent) с TTL и ключом, в который входит версия модели."""
import numpy as np

LATENCY_MS = {"edge": 1, "hot": 20, "persistent": 150, "miss": 1100}  # наши условные числа
TTL = {"edge": 120, "hot": 3600, "persistent": 7 * 86400}  # секунды


class TieredCache:
    def __init__(self):
        self.tiers = {name: {} for name in TTL}  # ключ -> (значение, время записи)
        self.stats = dict.fromkeys(list(TTL) + ["miss"], 0)

    def key(self, tower, modality, ts, model_version):  # ключ: башня, modality, окно в 5 минут, версия модели
        return f"{tower}|{modality}|{ts // 300}|{model_version}"

    def get(self, k, now):
        for name in TTL:  # сначала edge, потом hot, потом persistent
            hit = self.tiers[name].get(k)
            if hit and now - hit[1] < TTL[name]:
                self.stats[name] += 1
                return name
        self.stats["miss"] += 1
        return "miss"

    def put(self, k, now, value="результат"):
        for name in TTL:
            self.tiers[name][k] = (value, now)


rng = np.random.default_rng(3)
cache, total_ms, now = TieredCache(), 0, 0
towers = [f"A{i}" for i in range(1, 9)]
for step in range(400):
    now += int(rng.integers(5, 40))
    version = "v1" if step < 300 else "v2"  # на шаге 300 обновили модель
    tower = towers[min(int(rng.exponential(2)), 7)]  # популярные башни спрашивают чаще
    k = cache.key(tower, "log", now, version)
    where = cache.get(k, now)
    if where == "miss":
        cache.put(k, now)
    total_ms += LATENCY_MS[where]
print("попадания по уровням:", cache.stats)
print(f"средняя задержка: {total_ms / 400:.0f} ms, без кэша было бы {LATENCY_MS['miss']} ms")
v2 = [k for k in cache.tiers["edge"] if k.endswith("|v2")]
print("записей v2 в edge:", len(v2), "| v1 после обновления модели не читаются: ключ другой")
