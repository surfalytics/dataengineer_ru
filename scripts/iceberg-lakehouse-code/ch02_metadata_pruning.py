"""Глава 2: слои метаданных, hidden partitioning, отсечение файлов и time travel."""
import datetime as dt
import os
import tempfile

import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.partitioning import PartitionField, PartitionSpec
from pyiceberg.schema import Schema
from pyiceberg.transforms import DayTransform
from pyiceberg.types import DoubleType, LongType, NestedField, TimestampType

tmp = tempfile.mkdtemp(prefix="ice_ch02_")
catalog = SqlCatalog("demo", uri=f"sqlite:///{tmp}/catalog.db", warehouse=f"file://{tmp}/wh")
catalog.create_namespace("db")

schema = Schema(
    NestedField(1, "order_id", LongType(), required=False),
    NestedField(2, "event_ts", TimestampType(), required=False),
    NestedField(3, "total", DoubleType(), required=False),
)
# hidden partitioning: partition считается из event_ts, отдельного столбца нет
spec = PartitionSpec(PartitionField(source_id=2, field_id=1000, transform=DayTransform(), name="event_day"))
table = catalog.create_table("db.sales", schema=schema, partition_spec=spec)

arrow_schema = pa.schema([("order_id", pa.int64()), ("event_ts", pa.timestamp("us")), ("total", pa.float64())])

def batch(day, start, totals):
    ts = dt.datetime(2024, 1, day, 10, 0)
    return pa.table({"order_id": list(range(start, start + len(totals))),
                     "event_ts": [ts] * len(totals), "total": totals}, schema=arrow_schema)

# три записи = три snapshot, по одному файлу в разные дни (диапазоны как на рисунке в книге)
table.append(batch(1, 1, [30.0, 65.56]))
first_id = table.current_snapshot().snapshot_id
table.append(batch(2, 3, [70.0, 120.56]))
table.append(batch(3, 5, [150.0, 180.0]))

print("Столбцы таблицы:", [f.name for f in table.schema().fields])
print("Spec разбиения:", [(f.name, str(f.transform)) for f in table.spec().fields])
print("Snapshot-ов:", len(table.snapshots()))

print("\nСтатистика файлов из манифестов (total):")
files = table.inspect.files().to_pylist()
for r in sorted(files, key=lambda r: r["partition"]["event_day"]):
    m = r["readable_metrics"]["total"]
    print(" ", r["partition"]["event_day"], m["lower_bound"], m["upper_bound"])

def n_files(**kw):
    return len(list(table.scan(**kw).plan_files()))

print("\nФайлов в плане чтения:")
print("  без фильтра:             ", n_files())
print("  total > 100:             ", n_files(row_filter="total > 100"))
print("  event_ts за 2 января:    ", n_files(row_filter="event_ts >= '2024-01-02T00:00:00' AND event_ts < '2024-01-03T00:00:00'"))

print("\nTime travel:")
print("  строк сейчас:            ", table.scan().to_arrow().num_rows)
print("  строк в первом snapshot: ", table.scan(snapshot_id=first_id).to_arrow().num_rows)

meta = sorted(os.listdir(f"{tmp}/wh/db/sales/metadata"))
print("\nФайлы метаданных:")
print("  metadata.json:", sum(f.endswith(".metadata.json") for f in meta))
print("  списки манифестов (snap-*.avro):", sum(f.startswith("snap-") for f in meta))
print("  манифесты (*-m0.avro):", sum(f.endswith("-m0.avro") for f in meta))
