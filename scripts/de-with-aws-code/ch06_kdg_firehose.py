"""Глава 6: поток KDG -> Firehose -> S3. Без AWS: буфер и префикс считаем локально."""
import json
import os
import random
import tempfile
from datetime import datetime, timedelta, timezone

import duckdb

# Буфер Firehose: пишем, когда достигнут размер ИЛИ интервал, что раньше.
def flush_after(mb_per_sec, buffer_mb, interval_s):
    return min(buffer_mb / mb_per_sec, interval_s)

print("128 МБ / 900 с, поток 1 МБ/с  ->", round(flush_after(1, 128, 900)), "с")
print("128 МБ / 900 с, поток 0,1 МБ/с ->", round(flush_after(0.1, 128, 900)), "с")

# Шаблон KDG: взвешенный eventType и случайный film_id
rnd = random.Random(42)
start = datetime(2024, 1, 31, 23, 58, 0, tzinfo=timezone.utc)
RATE, SECONDS, INTERVAL = 10, 150, 60  # 10 записей/с, интервал буфера 60 с
distributors = ["amazon prime", "google play", "apple itunes", "vudo", "fandango now", "microsoft", "youtube"]
platforms = ["ios", "android", "xbox", "playstation", "smart tv", "other"]

batches, current, batch_start = [], [], 0
for s in range(SECONDS):
    ts = start + timedelta(seconds=s)
    for _ in range(RATE):
        current.append({
            "timestamp": ts.isoformat(),
            "eventType": rnd.choices(["rent", "buy", "trailer"], weights=[0.3, 0.1, 0.6])[0],
            "film_id": rnd.randint(1, 1000),
            "distributor": rnd.choice(distributors),
            "platform": rnd.choice(platforms),
        })
    if s + 1 - batch_start >= INTERVAL:  # сработал интервал в 60 с
        batches.append((start + timedelta(seconds=s), current))
        current, batch_start = [], s + 1
if current:
    batches.append((start + timedelta(seconds=SECONDS - 1), current))

with tempfile.TemporaryDirectory() as d:
    for i, (ts, rows) in enumerate(batches):
        # префикс как в книге: streaming/!{timestamp:yyyy/MM/}
        folder = os.path.join(d, "streaming", ts.strftime("%Y/%m"))
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, f"batch-{i}.json"), "w") as f:
            f.write("\n".join(json.dumps(r) for r in rows))
    print("файлов в S3:", [(b[0].strftime("%Y/%m"), len(b[1])) for b in batches])
    con = duckdb.connect()
    glob = os.path.join(d, "streaming", "*", "*", "*.json")
    # то же, что делает Athena после crawler: year и month становятся столбцами-партициями
    print(con.sql(f"""
        SELECT regexp_extract(filename, 'streaming/(\\d+)/(\\d+)/', 1) AS year,
               regexp_extract(filename, 'streaming/(\\d+)/(\\d+)/', 2) AS month,
               eventType, count(*) AS n
        FROM read_json('{glob}', filename = true)
        GROUP BY ALL ORDER BY 1, 2, 3
    """).df().to_string(index=False))
