"""Глава 6: append, overwrite и snapshot в Iceberg (PyIceberg + DuckDB)."""
import tempfile
from datetime import date

import duckdb
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.expressions import EqualTo
from pyiceberg.partitioning import PartitionField, PartitionSpec
from pyiceberg.schema import Schema
from pyiceberg.transforms import IdentityTransform
from pyiceberg.types import DateType, DoubleType, LongType, NestedField

wh = tempfile.mkdtemp()
cat = SqlCatalog("demo", uri=f"sqlite:///{wh}/cat.db", warehouse=f"file://{wh}")
cat.create_namespace("shop")
schema = Schema(
    NestedField(1, "id", LongType(), required=False),
    NestedField(2, "order_date", DateType(), required=False),
    NestedField(3, "amount", DoubleType(), required=False),
)
spec = PartitionSpec(PartitionField(2, 1000, IdentityTransform(), "order_date"))
t = cat.create_table("shop.orders", schema=schema, partition_spec=spec)


def batch(rows):
    return pa.table({
        "id": pa.array([r[0] for r in rows], pa.int64()),
        "order_date": pa.array([r[1] for r in rows], pa.date32()),
        "amount": pa.array([r[2] for r in rows], pa.float64()),
    })


d1, d2 = date(2026, 1, 1), date(2026, 1, 2)
t.append(batch([(1, d1, 10.0), (2, d1, 20.0), (3, d2, 30.0)]))  # пакет 1
t.append(batch([(4, d2, 40.0), (5, d2, 50.0)]))  # пакет 2: микропакет
# перезаписываем один partition: день d2 пересчитан заново
t.overwrite(batch([(3, d2, 35.0), (4, d2, 40.0)]), overwrite_filter=EqualTo("order_date", d2))

orders = t.scan().to_arrow()
for s in t.inspect.snapshots().to_pylist():
    print("snapshot", s["operation"])
print("файлов данных:", t.inspect.files().num_rows)
print(duckdb.sql("SELECT order_date, count(*) AS n, sum(amount) AS total "
                 "FROM orders GROUP BY 1 ORDER BY 1").fetchall())
