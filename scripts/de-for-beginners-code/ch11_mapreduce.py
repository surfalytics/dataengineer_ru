"""Глава 11: MapReduce на малом примере: word count с тремя reducer."""
from collections import defaultdict

LINES = ["Deer Bear River", "Car Car River", "Deer Car Bear"]
N_REDUCERS = 3


def map_phase(line):
    """Map: из одной строки делаем пары (слово, 1)."""
    return [(word, 1) for word in line.split()]


def partition(key):
    """Какой reducer получит ключ. Берём сумму кодов букв: она стабильна между запусками, в отличие от hash()."""
    return sum(map(ord, key)) % N_REDUCERS


def shuffle(pairs):
    """Shuffle: раскладываем пары по reducer и группируем по ключу."""
    buckets = [defaultdict(list) for _ in range(N_REDUCERS)]
    for key, value in pairs:
        buckets[partition(key)][key].append(value)
    return buckets


def reduce_phase(bucket):
    """Reduce: складываем единицы каждого ключа."""
    return {key: sum(values) for key, values in sorted(bucket.items())}


mapped = [map_phase(line) for line in LINES]  # каждая строка идёт на свой узел
for i, pairs in enumerate(mapped, 1):
    print(f"map {i}: {pairs}")

all_pairs = [pair for pairs in mapped for pair in pairs]
buckets = shuffle(all_pairs)
for r, bucket in enumerate(buckets):
    print(f"reducer {r} получил: {dict(sorted(bucket.items()))}")

result = {}
for bucket in buckets:
    result.update(reduce_phase(bucket))
print("итог:", dict(sorted(result.items())))
