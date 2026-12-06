"""Глава 4: запускает все запросы главы из ch04_sql_examples.sql в DuckDB и печатает результаты."""
from pathlib import Path

import duckdb

sql = (Path(__file__).parent / "ch04_sql_examples.sql").read_text(encoding="utf-8")
# убираем комментарии-строки и делим на запросы по «;»
text = "\n".join(l for l in sql.splitlines() if not l.lstrip().startswith("--"))
statements = [s.strip() for s in text.split(";") if s.strip()]

con = duckdb.connect()
shown = 0
for s in statements:
    cur = con.execute(s)
    if cur.description:
        shown += 1
        print(f"# результат {shown}: {[c[0] for c in cur.description]}")
        for row in cur.fetchall():
            print(row)
print(f"запросов: {len(statements)}, с выводом: {shown}")
