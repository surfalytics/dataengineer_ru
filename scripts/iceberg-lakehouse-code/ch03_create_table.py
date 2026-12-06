# Глава 3: таблица Iceberg без Docker. PyIceberg + SQLite-каталог + локальная папка вместо MinIO
import collections, pathlib, tempfile
from datetime import date
from decimal import Decimal
import duckdb
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog

tmp = tempfile.mkdtemp()  # каждый запуск начинается с чистой папки
catalog = SqlCatalog("lake", uri=f"sqlite:///{tmp}/catalog.db", warehouse=f"file://{tmp}/warehouse")
catalog.create_namespace("sales")

# «Postgres»: те же 5 строк, что в книге
rows = [
    ("Slim Fit Jeans", "Denim", "89.99", date(2024, 3, 1), "New York", "Spring Launch"),
    ("Leather Jacket", "Outerwear", "249.99", date(2024, 3, 1), "Los Angeles", "Spring Launch"),
    ("Graphic T-Shirt", "Tops", "39.99", date(2024, 3, 2), "Chicago", "March Madness"),
    ("Summer Dress", "Dresses", "129.99", date(2024, 3, 3), "New York", "March Madness"),
    ("Casual Sneakers", "Footwear", "99.99", date(2024, 3, 3), "Los Angeles", "Spring Launch"),
]
cols = ["product_name", "category", "sales_amount", "sales_date", "store_location", "campaign_name"]
data = {c: [r[i] if c != "sales_amount" else Decimal(r[i]) for r in rows] for i, c in enumerate(cols)}
schema = pa.schema([("product_name", pa.string()), ("category", pa.string()),
                    ("sales_amount", pa.decimal128(10, 2)), ("sales_date", pa.date32()),
                    ("store_location", pa.string()), ("campaign_name", pa.string())])
sales_df = pa.table(data, schema=schema)

table = catalog.create_table("sales.fashion_sales", schema=sales_df.schema)
table.append(sales_df)  # аналог writeTo(...).createOrReplace() в Spark

# что лежит в «хранилище»: Parquet, JSON и Avro
kinds = collections.Counter(p.suffix for p in pathlib.Path(tmp, "warehouse").rglob("*") if p.is_file())
print("файлы в warehouse:", dict(sorted(kinds.items())))

# читаем через DuckDB, как BI читает через Dremio
fashion_sales = table.scan().to_arrow()
duckdb.sql("""
    SELECT category, SUM(sales_amount) AS total
    FROM fashion_sales GROUP BY category ORDER BY total DESC
""").show()
