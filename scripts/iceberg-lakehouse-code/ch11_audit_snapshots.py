"""Глава 11: аудит через snapshot, метки и ветки, удержание ссылок."""
import tempfile
from datetime import datetime, timedelta, timezone

import duckdb
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.expressions import LessThan
from pyiceberg.types import StringType

tmp = tempfile.mkdtemp(prefix="ch11_audit_")
cat = SqlCatalog("local", uri=f"sqlite:///{tmp}/cat.db", warehouse=f"file://{tmp}/wh")
cat.create_namespace("db")
schema = pa.schema([("id", pa.int64()), ("amount", pa.int64())])


def rows(lo, hi):
    return pa.table({"id": list(range(lo, hi)), "amount": [10] * (hi - lo)}, schema=schema)


t = cat.create_table("db.sales", schema=schema)
t.append(rows(0, 50), snapshot_properties={"job": "daily_etl", "run": "1"})
t.append(rows(50, 190), snapshot_properties={"job": "daily_etl", "run": "2"})
# Подозрительная перезапись: удалили 50 строк, добавили 48.
t.overwrite(rows(1000, 1048), overwrite_filter=LessThan("id", 50), snapshot_properties={"job": "fix_script", "run": "3"})
t.append(rows(2000, 2120), snapshot_properties={"job": "daily_etl", "run": "4"})
t.refresh()

con = duckdb.connect()
snaps = t.inspect.snapshots().to_pylist()
flat = [
    {
        "n": i + 1,
        "operation": s["operation"],
        "job": dict(s["summary"]).get("job"),
        "added": int(dict(s["summary"]).get("added-records", 0)),
        "deleted": int(dict(s["summary"]).get("deleted-records", 0)),
        "total": int(dict(s["summary"]).get("total-records", 0)),
    }
    for i, s in enumerate(snaps)
]
con.register("snaps", pa.Table.from_pylist(flat))
print("История snapshot:")
print(con.sql("SELECT * FROM snaps ORDER BY n").fetchdf().to_string(index=False))
print("\nПодозрительные коммиты (удалили больше, чем добавили):")
print(con.sql("SELECT n, job, added, deleted FROM snaps WHERE deleted > added").fetchdf().to_string(index=False))

# Метка и ветка: ссылки защищают snapshot от удаления.
first_id = snaps[0]["snapshot_id"]
t.manage_snapshots().create_tag(first_id, "release_2026_01").commit()
t.manage_snapshots().create_branch(snaps[-1]["snapshot_id"], "dev", max_ref_age_ms=604_800_000).commit()
t.refresh()
print("\nТаблица refs:")
for r in sorted(t.inspect.refs().to_pylist(), key=lambda r: r["name"]):
    print(f"  {r['name']:<16} {r['type']:<7} max_ref_age_ms={r['max_reference_age_in_ms']}")

before = len(t.inspect.snapshots())
t.maintenance.expire_snapshots().older_than(datetime.now(timezone.utc) + timedelta(seconds=5)).commit()
t.refresh()
print(f"\nexpire всех старых snapshot: было {before}, осталось {len(t.inspect.snapshots())}")
print("snapshot с меткой на месте:", first_id in [s["snapshot_id"] for s in t.inspect.snapshots().to_pylist()])

# Смена схемы: новый файл метаданных, но не новый snapshot.
n_snap, n_log = len(t.inspect.snapshots()), len(t.inspect.metadata_log_entries())
with t.update_schema() as u:
    u.add_column("channel", StringType())
t.refresh()
print(f"\nпосле add_column: snapshot {n_snap} -> {len(t.inspect.snapshots())}, записей metadata_log {n_log} -> {len(t.inspect.metadata_log_entries())}")
