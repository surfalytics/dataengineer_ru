"""Глава 10: мелкие файлы, метаданные таблицы и compaction (PyIceberg + DuckDB)."""
import tempfile
import duckdb
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog

tmp = tempfile.mkdtemp(prefix="ch10_small_")
catalog = SqlCatalog("local", uri=f"sqlite:///{tmp}/catalog.db", warehouse=f"file://{tmp}/warehouse")
catalog.create_namespace("db")

schema = pa.schema([("order_id", pa.int64()), ("region", pa.string()), ("amount", pa.float64())])
table = catalog.create_table("db.orders", schema=schema)

# Streaming: 20 коротких фиксаций, в каждой по 5 строк
for batch in range(20):
    rows = [{"order_id": batch * 5 + i, "region": "eu" if i % 2 else "us", "amount": 10.0 + i} for i in range(5)]
    table.append(pa.Table.from_pylist(rows, schema=schema))


def health(t, title):
    f = t.inspect.files().to_pandas()
    m = t.inspect.manifests().to_pandas()
    s = t.inspect.snapshots().to_pandas()
    print(f"{title}: data files={len(f)}, rows={int(f['record_count'].sum())}, "
          f"manifests={len(m)}, snapshots={len(s)}, rows per file={f['record_count'].mean():.1f}")


health(table, "до compaction")

# Запрос через DuckDB: читаем текущий snapshot как Arrow-таблицу
orders = table.scan().to_arrow()
print(duckdb.sql("SELECT region, count(*) AS n, sum(amount) AS total FROM orders GROUP BY region ORDER BY region").fetchall())

# Compaction: PyIceberg не умеет rewrite_data_files, поэтому читаем всё и пишем одним overwrite.
table.overwrite(orders)
table = catalog.load_table("db.orders")
health(table, "после compaction")
print("строк в таблице:", len(table.scan().to_arrow()))
