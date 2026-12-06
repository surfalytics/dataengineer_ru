"""Идея Redshift Spectrum: один запрос к «горячей» таблице в хранилище и к «холодным» файлам в озере."""
import tempfile
from pathlib import Path

import duckdb

con = duckdb.connect()
# «Хранилище»: продажи за последние 12 месяцев (на дату 2024-06-30)
con.execute("""
CREATE TABLE current_sales AS
SELECT d::DATE AS sale_date, s AS store, 10 + (hash(d::VARCHAR || s) % 90) AS amount
FROM generate_series(DATE '2023-07-01', DATE '2024-06-30', INTERVAL 1 DAY) g(d),
     generate_series(1, 3) st(s)""")

with tempfile.TemporaryDirectory() as tmp:
    hist = Path(tmp, "historical_sales.parquet")
    # «Озеро»: всё, что старше 12 месяцев, лежит файлом Parquet
    con.execute(f"""
    COPY (SELECT d::DATE AS sale_date, s AS store, 10 + (hash(d::VARCHAR || s) % 90) AS amount
          FROM generate_series(DATE '2022-01-01', DATE '2023-06-30', INTERVAL 1 DAY) g(d),
               generate_series(1, 3) st(s))
    TO '{hist}' (FORMAT parquet)""")
    rows = con.execute(f"""
    WITH all_sales AS (
      SELECT *, 'хранилище' AS source FROM current_sales
      UNION ALL
      SELECT *, 'озеро (S3)' AS source FROM read_parquet('{hist}')
    )
    SELECT year(sale_date) AS year, source, count(*) AS rows
    FROM all_sales GROUP BY ALL ORDER BY year, source""").fetchall()
for r in rows:
    print(r)
