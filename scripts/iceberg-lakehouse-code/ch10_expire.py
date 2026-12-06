"""Глава 10: удаление устаревших snapshot, метка и файлы без ссылок (PyIceberg)."""
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog

tmp = tempfile.mkdtemp(prefix="ch10_expire_")
catalog = SqlCatalog("local", uri=f"sqlite:///{tmp}/catalog.db", warehouse=f"file://{tmp}/warehouse")
catalog.create_namespace("db")
schema = pa.schema([("user_id", pa.int64()), ("email", pa.string())])
table = catalog.create_table("db.users", schema=schema)


def users(ids):
    return pa.Table.from_pylist([{"user_id": i, "email": f"user{i}@example.com"} for i in ids], schema=schema)


def parquet_files():
    return len(list(Path(tmp, "warehouse").rglob("*.parquet")))


def report(title):
    t = catalog.load_table("db.users")
    print(f"{title}: snapshots={len(t.snapshots())}, parquet в хранилище={parquet_files()}, "
          f"нужны текущему snapshot={len(t.inspect.files())}")


table.append(users([0, 1, 2]))   # snapshot 1, файл A
table.append(users([3, 4]))      # snapshot 2, файл B
first = table.snapshots()[0].snapshot_id
report("после двух append")

table.delete("user_id = 0")      # copy-on-write: файл A переписан без строки 0
table = catalog.load_table("db.users")
report("после DELETE user_id=0")

with table.manage_snapshots() as ms:   # метка держит snapshot 1
    ms.create_tag(first, "audit-2026")

def expire():
    t = catalog.load_table("db.users")
    t.maintenance.expire_snapshots().older_than(datetime.now(timezone.utc) + timedelta(days=1)).commit()

expire()
report("expire с меткой")
print("snapshot 1 жив:", first in [s.snapshot_id for s in catalog.load_table("db.users").snapshots()])

table = catalog.load_table("db.users")
with table.manage_snapshots() as ms:
    ms.remove_tag("audit-2026")
expire()
report("expire без метки")
print("текущие строки:", sorted(catalog.load_table("db.users").scan().to_arrow().column("user_id").to_pylist()))
