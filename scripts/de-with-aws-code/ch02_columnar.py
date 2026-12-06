"""Глава 2: строковый и колоночный формат. CSV хранит строки целиком, Parquet хранит каждый столбец отдельно."""
import os
import tempfile

import duckdb
import pyarrow.parquet as pq

con = duckdb.connect()
con.sql("""
CREATE TABLE sales AS
SELECT i AS sale_id,
       DATE '2026-01-01' + CAST(i % 90 AS INTEGER) AS sale_date,
       'S' || CAST(i % 20 AS VARCHAR) AS store_id,
       'P' || CAST(i % 50 AS VARCHAR) AS product_id,
       1 + i % 5 AS qty,
       ROUND(2 + (i % 40) * 0.5, 2) AS price,
       'Комментарий к продаже номер ' || CAST(i AS VARCHAR) AS note
FROM range(200000) t(i)
""")

with tempfile.TemporaryDirectory() as d:
    csv_path, pq_path = os.path.join(d, "sales.csv"), os.path.join(d, "sales.parquet")
    con.sql(f"COPY sales TO '{csv_path}' (HEADER)")
    con.sql(f"COPY sales TO '{pq_path}' (FORMAT parquet)")
    csv_kb, pq_kb = os.path.getsize(csv_path) // 1024, os.path.getsize(pq_path) // 1024
    print(f"CSV:     {csv_kb} КБ")
    print(f"Parquet: {pq_kb} КБ (в {csv_kb / pq_kb:.1f} раза меньше)")

    # Аналитический запрос нуждается в одном столбце. Parquet читает только его.
    one = pq.read_table(pq_path, columns=["price"])
    full = pq.read_table(pq_path)
    print(f"Читаем 1 столбец: {one.nbytes // 1024} КБ в памяти")
    print(f"Читаем все {full.num_columns} столбцов: {full.nbytes // 1024} КБ в памяти")
    print("Средняя цена:", con.sql(f"SELECT ROUND(AVG(price), 2) FROM '{pq_path}'").fetchone()[0])
