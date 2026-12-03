# Проверяем на случайных отношениях: пересечение не добавляет мощности языку.
# E1 ∩ E2 = E1 − (E1 − E2) = E1 ⋈ E2 (если у E1 и E2 одна схема).
import random

import duckdb

rng = random.Random(2)
con = duckdb.connect()
con.execute("CREATE TABLE e1 (x INT, y INT)")
con.execute("CREATE TABLE e2 (x INT, y INT)")

QUERIES = {
    "intersect": "SELECT * FROM e1 INTERSECT SELECT * FROM e2",
    "minus_minus": "SELECT * FROM e1 EXCEPT (SELECT * FROM e1 EXCEPT SELECT * FROM e2)",
    "natural_join": "SELECT * FROM e1 NATURAL JOIN e2",
}


def random_relation():
    # Отношение — множество кортежей, поэтому дубликатов нет
    rows = {(rng.randint(1, 4), rng.randint(1, 3)) for _ in range(rng.randint(0, 8))}
    return sorted(rows)


mismatches = 0
for _ in range(300):
    for table in ("e1", "e2"):
        con.execute(f"DELETE FROM {table}")
        for row in random_relation():
            con.execute(f"INSERT INTO {table} VALUES (?, ?)", row)
    results = {name: sorted(con.execute(sql).fetchall()) for name, sql in QUERIES.items()}
    if not (results["intersect"] == results["minus_minus"] == results["natural_join"]):
        mismatches += 1

print("проверено пар отношений: 300")
print("расхождений:", mismatches)
