"""Глава 1: запускает ch01_practice.sql в DuckDB и печатает результаты запросов."""
from pathlib import Path

import duckdb

sql = (Path(__file__).parent / "ch01_practice.sql").read_text()
con = duckdb.connect()
for stmt in sql.split(";"):
    body = "\n".join(l for l in stmt.splitlines() if not l.strip().startswith("--")).strip()
    if not body:
        continue
    rel = con.sql(body)
    if rel is not None:
        print(rel.fetchall())
