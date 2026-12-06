"""Глава 11: триггеры обслуживания по таблицам метаданных и политики на таблицу."""
import tempfile
import duckdb
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog

tmp = tempfile.mkdtemp(prefix="ch11_trig_")
cat = SqlCatalog("local", uri=f"sqlite:///{tmp}/cat.db", warehouse=f"file://{tmp}/wh")
cat.create_namespace("db")
schema = pa.schema([("id", pa.int64()), ("city", pa.string())])

# Политики на таблицу: у каждой свой порог мелких файлов и срок хранения.
POLICIES = {
    "db.events": {"min_file_bytes": 20_000_000, "max_small_files": 10, "keep_snapshots": 3},
    "db.monthly_report": {"min_file_bytes": 20_000_000, "max_small_files": 50, "keep_snapshots": 20},
}


def make_table(name, commits):
    t = cat.create_table(name, schema=schema)
    for i in range(commits):
        t.append(pa.table({"id": list(range(i * 10, i * 10 + 10)), "city": ["Берлин"] * 10}, schema=schema))
    return t


def small_files(t, min_bytes):
    con = duckdb.connect()
    con.register("files", t.inspect.files().select(["content", "file_size_in_bytes"]))
    return con.sql(f"SELECT count(*) FROM files WHERE content = 0 AND file_size_in_bytes < {min_bytes}").fetchone()[0]


def snapshot_count(t):
    t.refresh()
    return len(t.inspect.snapshots())


def compact(t):
    """Уплотнение: читаем всё и перезаписываем одним файлом (аналог rewrite_data_files)."""
    t.overwrite(t.scan().to_arrow())


def maintain(name):
    t = cat.load_table(name)
    p = POLICIES[name]
    n = small_files(t, p["min_file_bytes"])
    print(f"{name}: мелких файлов {n}, порог {p['max_small_files']}")
    if n > p["max_small_files"]:
        compact(t)
        print(f"  -> compaction: мелких файлов стало {small_files(cat.load_table(name), p['min_file_bytes'])}")
    else:
        print("  -> ничего не делаем")
    t = cat.load_table(name)
    before = snapshot_count(t)
    old = [s.snapshot_id for s in sorted(t.snapshots(), key=lambda s: s.timestamp_ms)][: -p["keep_snapshots"]]
    if old:
        t.maintenance.expire_snapshots().by_ids(old).commit()
    t = cat.load_table(name)
    print(f"  snapshot: было {before}, стало {snapshot_count(t)}")
    # Метрика в формате Prometheus (в книге её отправляют в Pushgateway).
    print(f'  iceberg_snapshot_count{{table="{name}"}} {snapshot_count(t)}')


make_table("db.events", 12)
make_table("db.monthly_report", 2)
for name in POLICIES:
    maintain(name)
