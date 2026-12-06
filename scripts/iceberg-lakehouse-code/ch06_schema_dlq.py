"""Глава 6: fail-fast, controlled casting, dead-letter queue и schema evolution."""
import tempfile

import duckdb
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.schema import Schema
from pyiceberg.types import LongType, NestedField, StringType

wh = tempfile.mkdtemp()
cat = SqlCatalog("demo", uri=f"sqlite:///{wh}/cat.db", warehouse=f"file://{wh}")
cat.create_namespace("app")
schema = Schema(
    NestedField(1, "id", LongType(), required=False),
    NestedField(2, "event", StringType(), required=False),
)
events = cat.create_table("app.events", schema=schema)
dlq = cat.create_table("app.events_dlq", schema=Schema(
    NestedField(1, "raw", StringType(), required=False),
    NestedField(2, "reason", StringType(), required=False),
))


def validate(rec):
    """Возвращает (запись, None) или (None, причина)."""
    if rec.get("event") is None:  # fail-fast на обязательном поле
        return None, "нет поля event"
    try:
        return {"id": int(rec["id"]), "event": rec["event"]}, None  # controlled casting
    except (TypeError, ValueError):
        return None, "id не число"


incoming = [{"id": "1", "event": "view"}, {"id": "x", "event": "buy"}, {"id": 3}]
good, bad = [], []
for r in incoming:
    ok, why = validate(r)
    if ok:
        good.append(ok)
    else:
        bad.append({"raw": str(r), "reason": why})
events.append(pa.Table.from_pylist(good, schema=pa.schema([("id", pa.int64()), ("event", pa.string())])))
dlq.append(pa.Table.from_pylist(bad, schema=pa.schema([("raw", pa.string()), ("reason", pa.string())])))
print("в таблице:", events.scan().to_arrow().num_rows, "в DLQ:", dlq.scan().to_arrow().num_rows)

# в источнике появилось новое поле: расширяем схему, старые файлы не трогаем
with events.update_schema() as u:
    u.add_column("device", StringType())
events.append(pa.Table.from_pylist(
    [{"id": 4, "event": "view", "device": "ios"}],
    schema=pa.schema([("id", pa.int64()), ("event", pa.string()), ("device", pa.string())])))
rows = events.scan().to_arrow()
print(duckdb.sql("SELECT * FROM rows ORDER BY id").fetchall())
print("причины в DLQ:", [r["reason"] for r in dlq.scan().to_arrow().to_pylist()])
