"""Глава 11: логическое и физическое удаление строки."""
import tempfile
from pathlib import Path

import duckdb
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog

tmp = tempfile.mkdtemp(prefix="ch11_del_")
cat = SqlCatalog("local", uri=f"sqlite:///{tmp}/cat.db", warehouse=f"file://{tmp}/wh")
cat.create_namespace("db")
schema = pa.schema([("id", pa.int64()), ("email", pa.string())])
t = cat.create_table("db.users", schema=schema)
t.append(pa.table({"id": [1, 2, 3], "email": ["a@x.io", "b@x.io", "c@x.io"]}, schema=schema))
t.append(pa.table({"id": [4, 5], "email": ["d@x.io", "e@x.io"]}, schema=schema))
old_id = t.current_snapshot().snapshot_id
data_dir = Path(tmp) / "wh" / "db" / "users" / "data"


def on_disk():
    return sorted(data_dir.glob("*.parquet"))


def rows_with_email_on_disk(email):
    files = ", ".join(f"'{p}'" for p in on_disk())
    return duckdb.sql(f"SELECT count(*) FROM read_parquet([{files}]) WHERE email = '{email}'").fetchone()[0]


print("1. До удаления: файлов на диске", len(on_disk()), "| строка b@x.io на диске:", rows_with_email_on_disk("b@x.io"))

t.delete("id = 2")  # логическое удаление: новый snapshot
t.refresh()
print("2. После DELETE: строк в текущей таблице", len(t.scan().to_arrow()), "| файлов на диске", len(on_disk()))
print("   time travel к старому snapshot видит строку:", "b@x.io" in t.scan(snapshot_id=old_id).to_arrow()["email"].to_pylist())
print("   строка b@x.io на диске:", rows_with_email_on_disk("b@x.io"))

# Expire: убираем все snapshot, кроме текущего.
current = t.current_snapshot().snapshot_id
old = [s.snapshot_id for s in t.snapshots() if s.snapshot_id != current]
t.maintenance.expire_snapshots().by_ids(old).commit()
t.refresh()
print("3. После expire_snapshots: snapshot осталось", len(t.snapshots()), "| файлов на диске", len(on_disk()))

# Файлы без ссылок: на диске есть, в таблице нет (аналог remove_orphan_files).
referenced = {Path(p.removeprefix("file://")) for p in t.inspect.files().to_pydict()["file_path"]}
orphans = [p for p in on_disk() if p not in referenced]
print("   файлов без ссылок:", len(orphans), "| строка b@x.io на диске:", rows_with_email_on_disk("b@x.io"))
for p in orphans:
    p.unlink()
print("4. После очистки: файлов на диске", len(on_disk()), "| строка b@x.io на диске:", rows_with_email_on_disk("b@x.io"))
