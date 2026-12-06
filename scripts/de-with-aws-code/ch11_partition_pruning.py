# Формат и партиции: CSV против Parquet, и сколько файлов читает запрос за один день
import glob, pathlib, tempfile
import duckdb
import pyarrow.parquet as pq

con = duckdb.connect()
con.sql("SET threads=1")
con.sql("""
CREATE TABLE sales AS
SELECT i AS sale_id, d AS sale_date,
       year(d) AS year, month(d) AS month, day(d) AS day,
       hash(i) % 50 AS store_id, hash(i + 1) % 300 AS product_id,
       round((hash(i + 2) % 10000) / 100, 2) AS sale_amount,
       'order-' || (hash(i + 3) % 100000) AS comment
FROM (SELECT i, DATE '2023-09-01' + CAST(i % 61 AS INTEGER) AS d FROM range(30000) t(i))
""")
root = pathlib.Path(tempfile.mkdtemp())
con.sql(f"COPY sales TO '{root}/sales.csv' (HEADER)")
con.sql(f"COPY sales TO '{root}/sales.parquet' (FORMAT parquet, COMPRESSION snappy)")
con.sql(f"COPY sales TO '{root}/part' (FORMAT parquet, PARTITION_BY (year, month, day))")

kb = lambda p: round(pathlib.Path(p).stat().st_size / 1024)
print("CSV, КБ:", kb(root / "sales.csv"))
print("Parquet (snappy), КБ:", kb(root / "sales.parquet"))

files = glob.glob(f"{root}/part/**/*.parquet", recursive=True)
hit = [f for f in files if "year=2023/month=9/day=30/" in f]
print("Файлов в партициях:", len(files), "| читает запрос за 30 сентября:", len(hit))

meta = pq.ParquetFile(root / "sales.parquet").metadata.row_group(0)
size = {meta.column(i).path_in_schema: meta.column(i).total_compressed_size for i in range(meta.num_columns)}
need = size["store_id"] + size["sale_amount"]
print(f"2 колонки из {len(size)} дают {need / sum(size.values()):.0%} байт файла")
