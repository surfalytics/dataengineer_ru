"""Глава 7: CSV и Parquet, partitioning по году, метаданные Parquet.
Данные строятся в SQL функцией hash(): случайности нет, результат всегда один."""
import os
import tempfile

import duckdb

con = duckdb.connect()
con.execute("SET threads = 1")
con.execute("""
CREATE TABLE sales AS
SELECT i AS sale_id,
       2020 + i % 4 AS year,
       1 + hash(i) % 12 AS month,
       ['milk', 'bread', 'cheese', 'apple'][(1 + hash(i + 1) % 4)::BIGINT] AS product,
       round((hash(i + 2) % 100000) / 100, 2) AS amount
FROM range(400000) t(i)
""")


def kb(path):
    return round(os.path.getsize(path) / 1024)


with tempfile.TemporaryDirectory() as tmp:
    csv, pq = f"{tmp}/sales.csv", f"{tmp}/sales.parquet"
    con.execute(f"COPY (SELECT * FROM sales ORDER BY sale_id) TO '{csv}' (HEADER)")
    con.execute(f"COPY (SELECT * FROM sales ORDER BY sale_id) TO '{pq}' (FORMAT parquet, COMPRESSION snappy)")
    print(f"CSV: {kb(csv)} КБ, Parquet: {kb(pq)} КБ, отношение {kb(csv) / kb(pq):.1f}")

    # Число строк лежит в метаданных файла: данные читать не нужно
    rows = con.execute(f"SELECT sum(num_rows) FROM parquet_file_metadata('{pq}')").fetchone()[0]
    print("строк по метаданным:", rows)

    # min и max каждого row group: если искомое значение вне диапазона, группу пропускают
    stats = con.execute(
        f"SELECT stats_min_value, stats_max_value FROM parquet_metadata('{pq}') "
        "WHERE path_in_schema = 'amount'"
    ).fetchall()
    skipped = sum(1 for _, mx in stats if float(mx) <= 1000)
    found = con.execute(f"SELECT count(*) FROM read_parquet('{pq}') WHERE amount > 1000").fetchone()[0]
    print(f"WHERE amount > 1000: пропущено row group {skipped} из {len(stats)}, найдено строк {found}")

    # Hive partitioning: одна папка на год
    root = f"{tmp}/sales_by_year"
    con.execute(f"COPY sales TO '{root}' (FORMAT parquet, PARTITION_BY (year))")
    print("папки:", sorted(os.listdir(root)))
    q = (f"SELECT count(DISTINCT filename) FROM read_parquet('{root}/*/*.parquet', "
         "hive_partitioning = true, filename = true)")
    print("файлов без фильтра:", con.execute(q).fetchone()[0])
    print("файлов при WHERE year = 2020:", con.execute(q + " WHERE year = 2020").fetchone()[0])
