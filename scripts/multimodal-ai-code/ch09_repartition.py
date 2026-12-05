"""Глава 9: semantic-aware repartitioning и speculative execution.
Делим файлы по executors двумя способами: по размеру в МБ и по «весу» работы."""
import numpy as np

rng = np.random.default_rng(9)
files = []  # (modality, size_mb)
for _ in range(8):
    files.append(("imaging", float(rng.integers(400, 500))))
for _ in range(40):
    files.append(("telemetry", float(rng.integers(1, 4))))
for _ in range(40):
    files.append(("notes", float(rng.integers(1, 6))))
order = rng.permutation(len(files))
files = [files[i] for i in order]

# Время обработки на 1 МБ (условные секунды): снимки требуют GPU и намного дороже
COST = {"imaging": 0.5, "telemetry": 2.0, "notes": 3.0}
work = [size * COST[m] for m, size in files]
sizes = [size for _, size in files]
N_EXEC = 4

def naive_by_size(sizes, n):
    """Режем список подряд на куски с равным числом МБ."""
    target = sum(sizes) / n
    bins, acc, cur = [[] for _ in range(n)], 0.0, 0
    for i, s in enumerate(sizes):
        if acc >= target and cur < n - 1:
            cur, acc = cur + 1, 0.0
        bins[cur].append(i)
        acc += s
    return bins

def by_weight(work, n):
    """Тяжёлые файлы первыми, каждый кладём на самый свободный executor."""
    bins, load = [[] for _ in range(n)], [0.0] * n
    for i in sorted(range(len(work)), key=lambda k: -work[k]):
        j = load.index(min(load))
        bins[j].append(i)
        load[j] += work[i]
    return bins

for name, bins in [("по размеру", naive_by_size(sizes, N_EXEC)), ("по весу работы", by_weight(work, N_EXEC))]:
    loads = [sum(work[i] for i in b) for b in bins]
    makespan = max(loads)
    idle = 1 - sum(loads) / (makespan * N_EXEC)
    print(f"{name:15s} загрузка executors: {[round(x) for x in loads]}  итог: {makespan:.0f} с  простой: {idle:.0%}")

# Speculative execution: задача дольше 90-го перцентиля получает копию на другом executor
p90 = np.percentile(work, 90)
slow = [i for i, w in enumerate(work) if w > p90]
print(f"p90 времени задачи: {p90:.0f} с; задач для shadow copy: {len(slow)}")
