"""Глава 6: optimistic concurrency control. Два писателя, один конфликт, повтор."""
import logging
import tempfile

import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.schema import Schema
from pyiceberg.types import LongType, NestedField

logging.disable(logging.WARNING)  # убираем шум про повтор
wh = tempfile.mkdtemp()
cat = SqlCatalog("demo", uri=f"sqlite:///{wh}/cat.db", warehouse=f"file://{wh}")
cat.create_namespace("db")
schema = Schema(NestedField(1, "id", LongType(), required=False))
cat.create_table("db.t", schema=schema)
rows = lambda *ids: pa.table({"id": pa.array(ids, pa.int64())})

a = cat.load_table("db.t")  # писатель A видит пустую таблицу
b = cat.load_table("db.t")  # писатель B видит то же самое состояние
a.append(rows(1, 2))  # A фиксирует первым
# B работает со старым состоянием. Метаданные уже изменились,
# поэтому первая попытка B не проходит. PyIceberg сам читает новое
# состояние и повторяет фиксацию (в консоль уходит предупреждение о повторе).
b.append(rows(3))
print("строк в таблице:", cat.load_table("db.t").scan().to_arrow().num_rows)
print("snapshot:", len(cat.load_table("db.t").snapshots()))
