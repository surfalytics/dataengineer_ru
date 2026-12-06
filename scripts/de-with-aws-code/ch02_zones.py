"""Глава 2: зоны data lake в локальных папках (вместо бакетов S3) и запрос к горячим и холодным данным вместе."""
import os
import tempfile

import duckdb

con = duckdb.connect()
with tempfile.TemporaryDirectory() as root:
    landing, clean, curated = (os.path.join(root, z) for z in ("landing", "clean", "curated"))
    for z in (landing, clean, curated):
        os.makedirs(z)

    # landing zone: сырой файл от источника, как пришёл (с email)
    con.sql(f"""
    COPY (SELECT * FROM (VALUES
      (1, '2026-03-01', 'anna@example.com', 120.0),
      (2, '2026-03-01', 'ivan@example.com',  80.5),
      (3, '2026-03-02', 'anna@example.com',  40.0),
      (4, '2026-03-02', 'olga@example.com', 200.0)
    ) t(order_id, order_date, email, amount)) TO '{landing}/orders.csv' (HEADER)
    """)

    # clean zone: Parquet, партиции по дате, PII заменён хэшем
    con.sql(f"""
    COPY (SELECT order_id, CAST(order_date AS DATE) AS order_date,
                 substr(md5(email), 1, 8) AS email_hash, amount
          FROM read_csv('{landing}/orders.csv'))
    TO '{clean}' (FORMAT parquet, PARTITION_BY (order_date))
    """)

    # curated zone: готовая сводка для потребителей
    con.sql(f"""
    COPY (SELECT order_date, COUNT(*) AS orders, SUM(amount) AS revenue
          FROM read_parquet('{clean}/*/*.parquet', hive_partitioning = true)
          GROUP BY order_date ORDER BY order_date)
    TO '{curated}/daily_revenue.parquet' (FORMAT parquet)
    """)

    print("Файлы по зонам:")
    for base, _, files in sorted(os.walk(root)):
        for f in sorted(files):
            print("  ", os.path.relpath(os.path.join(base, f), root))
    print("\nCurated:")
    con.sql(f"SELECT * FROM '{curated}/daily_revenue.parquet'").show()

    # Hot/cold: свежие данные в «хранилище» (таблица), старые в «озере» (Parquet)
    con.sql("CREATE TABLE hot_orders AS SELECT * FROM (VALUES (5, DATE '2026-03-03', 'c1d2e3f4', 60.0)) t(order_id, order_date, email_hash, amount)")
    print("Один запрос по хранилищу и озеру:")
    con.sql(f"""
    SELECT order_date, SUM(amount) AS revenue FROM (
      SELECT order_id, order_date, email_hash, amount FROM hot_orders
      UNION ALL
      SELECT order_id, order_date, email_hash, amount FROM read_parquet('{clean}/*/*.parquet', hive_partitioning = true)
    ) GROUP BY order_date ORDER BY order_date
    """).show()
