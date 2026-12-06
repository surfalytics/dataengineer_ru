"""Глава 6: upsert (аналог MERGE INTO) через PyIceberg."""
import tempfile

import duckdb
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.schema import Schema
from pyiceberg.types import LongType, NestedField, StringType

wh = tempfile.mkdtemp()
cat = SqlCatalog("demo", uri=f"sqlite:///{wh}/cat.db", warehouse=f"file://{wh}")
cat.create_namespace("crm")
schema = Schema(
    NestedField(1, "id", LongType(), required=True),
    NestedField(2, "name", StringType(), required=False),
    NestedField(3, "age", LongType(), required=False),
    identifier_field_ids=[1],
)
t = cat.create_table("crm.people", schema=schema)
arrow_schema = pa.schema([
    pa.field("id", pa.int64(), nullable=False),
    pa.field("name", pa.string()),
    pa.field("age", pa.int64()),
])
t.append(pa.Table.from_pylist([{"id": 1, "name": "Bob", "age": 55}], schema=arrow_schema))

# staging: id 1 уже есть (обновить), id 2 новый (вставить)
staging = pa.Table.from_pylist(
    [{"id": 1, "name": "Bob", "age": 56}, {"id": 2, "name": "Ann", "age": 30}],
    schema=arrow_schema,
)
res = t.upsert(staging, join_cols=["id"])
print("обновлено:", res.rows_updated, "вставлено:", res.rows_inserted)
people = t.scan().to_arrow()
print(duckdb.sql("SELECT * FROM people ORDER BY id").fetchall())
