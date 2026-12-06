"""Глава 2: пять стадий жизненного цикла на маленьком примере.
source systems -> ingestion -> storage (staging) -> transformation -> serving.
Источник: события приложения в JSON Lines (данные генерируются с фиксированным seed).
Запуск: python3 -I scripts/de-for-beginners-code/ch02_lifecycle.py"""
import json
import random
import tempfile
from pathlib import Path

import duckdb

rng = random.Random(42)

# 1. Source systems: приложение пишет события в файл (полу-структурированные данные)
tmp = Path(tempfile.mkdtemp())
events = []
for i in range(1, 21):
    events.append({
        "event_id": i,
        "user": rng.choice(["anna", "bob", "dina", None]),
        "amount": rng.choice([10, 25, 40, -5]),
        "day": f"2026-03-0{rng.randint(1, 3)}",
    })
events.append(events[3])  # дубль: источник иногда присылает событие дважды
source_file = tmp / "events.jsonl"
source_file.write_text("\n".join(json.dumps(e) for e in events), encoding="utf-8")

con = duckdb.connect()

# 2. Ingestion + storage: забираем файл как есть в зону staging
con.execute(f"CREATE TABLE stg_events AS SELECT * FROM read_json_auto('{source_file}')")
print("staging:", con.execute("SELECT count(*) FROM stg_events").fetchone()[0], "строк")

# 3. Transformation: убираем дубли, пустых пользователей и неверные суммы
con.execute("""
    CREATE TABLE events_clean AS
    SELECT DISTINCT event_id, "user", amount, CAST(day AS DATE) AS day
    FROM stg_events
    WHERE "user" IS NOT NULL AND amount > 0
""")
print("clean:  ", con.execute("SELECT count(*) FROM events_clean").fetchone()[0], "строк")

# 4. Serving: готовая витрина для дашборда
rows = con.execute("""
    SELECT day, count(*) AS events, sum(amount) AS total
    FROM events_clean GROUP BY day ORDER BY day
""").fetchall()
for day, n, total in rows:
    print(day, n, total)
