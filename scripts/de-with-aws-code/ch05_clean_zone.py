"""Глава 5: шаг landing zone -> clean zone на DuckDB.
Проверка качества, стандартизация колонок и дат, Parquet, partition по дате."""
import os
import tempfile

import duckdb

con = duckdb.connect()

# Два источника с разными именами колонок и форматами дат (landing zone)
con.execute("""
CREATE TABLE landing_a AS SELECT * FROM (VALUES
  (1, 'C10', '03/01/2023', 120.0),
  (2, 'C11', '03/01/2023', 35.5),
  (3, 'C10', '03/02/2023', NULL),
  (4, 'C12', '03/02/2023', 80.0)
) t(OrderID, CustID, OrderDate, Amount)
""")
con.execute("""
CREATE TABLE landing_b AS SELECT * FROM (VALUES
  (5, 'C13', '2023-03-02', 15.0),
  (6, 'C11', '2023-03-03', -4.0),
  (7, 'C14', '2023-03-03', 60.0)
) t(order_id, customer_id, order_date, amount)
""")

# 1. Стандартизация: одни имена и один тип даты
con.execute("""
CREATE TABLE std AS
SELECT OrderID AS order_id, CustID AS customer_id,
       strptime(OrderDate, '%m/%d/%Y')::DATE AS order_date, Amount AS amount
FROM landing_a
UNION ALL
SELECT order_id, customer_id, order_date::DATE, amount FROM landing_b
""")

# 2. Проверка качества: сумма должна быть не пустой и больше нуля
con.execute("CREATE TABLE ok AS SELECT * FROM std WHERE amount IS NOT NULL AND amount > 0")
con.execute("CREATE TABLE bad AS SELECT * FROM std WHERE amount IS NULL OR amount <= 0")
print("принято строк:", con.execute("SELECT count(*) FROM ok").fetchone()[0])
print("отклонено строк:", con.execute("SELECT count(*) FROM bad").fetchone()[0])

# 3. Запись в clean zone: Parquet, partition по дате
with tempfile.TemporaryDirectory() as root:
    clean = os.path.join(root, "sales")
    con.execute(f"COPY ok TO '{clean}' (FORMAT parquet, PARTITION_BY (order_date))")
    print("partition-папки:", sorted(d for d in os.listdir(clean)))

    pattern = os.path.join(clean, "*", "*.parquet")
    q = f"""SELECT count(DISTINCT filename) FROM read_parquet('{pattern}',
            hive_partitioning = true, filename = true) {{where}}"""
    all_files = con.execute(q.format(where="")).fetchone()[0]
    one_day = con.execute(q.format(where="WHERE order_date = DATE '2023-03-02'")).fetchone()[0]
    print("файлов всего:", all_files)
    print("файлов для запроса за 2023-03-02:", one_day)
    print(con.execute(f"""SELECT order_date, count(*) AS orders, sum(amount) AS revenue
        FROM read_parquet('{pattern}', hive_partitioning = true)
        GROUP BY order_date ORDER BY order_date""").fetchall())
