"""Буфер Kinesis Firehose: файл пишется, когда достигнут лимит по размеру или по времени."""
import random

SIZE_LIMIT_KB = 1024   # лимит размера буфера: 1 МБ
TIME_LIMIT_S = 60      # лимит времени: 60 секунд

rng = random.Random(42)
events = []            # (время в секундах, размер записи в КБ)
t = 0.0
while t < 400:         # первые 2 минуты поток быстрый, потом медленный
    fast = t < 120
    t += rng.uniform(0.5, 2) if fast else rng.uniform(10, 20)
    events.append((t, rng.randint(40, 120) if fast else rng.randint(10, 30)))

buffer_kb, buffer_n, started = 0, 0, None
for ts, kb in events:
    if started is not None and ts - started >= TIME_LIMIT_S:
        print(f"t={ts:6.1f}s  запись в S3 по времени: {buffer_n} записей, {buffer_kb} КБ")
        buffer_kb, buffer_n, started = 0, 0, None
    if started is None:
        started = ts
    buffer_kb += kb
    buffer_n += 1
    if buffer_kb >= SIZE_LIMIT_KB:
        print(f"t={ts:6.1f}s  запись в S3 по размеру: {buffer_n} записей, {buffer_kb} КБ")
        buffer_kb, buffer_n, started = 0, 0, None
print(f"Остаток в буфере: {buffer_n} записей, {buffer_kb} КБ")
