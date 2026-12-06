"""Глава 2: минимальный lakehouse. Таблица Iceberg с hidden partitioning, snapshot, time travel, schema evolution.

Запуск: scripts/practical-de-apache-code/practical-python -I scripts/practical-de-apache-code/ch02_lakehouse.py
В книге: MinIO + REST-каталог + Jupyter. Здесь: каталог Hadoop во временной папке, Spark в local[2].
"""
import shutil
import tempfile
from pathlib import Path

from pyspark.sql import SparkSession

WAREHOUSE = tempfile.mkdtemp(prefix="ch02-warehouse-")

spark = (
    SparkSession.builder.master("local[2]").appName("ch02-lakehouse")
    .config("spark.ui.enabled", "false")
    .config("spark.sql.shuffle.partitions", "2")
    .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
    .config("spark.sql.catalog.lake", "org.apache.iceberg.spark.SparkCatalog")
    .config("spark.sql.catalog.lake.type", "hadoop")
    .config("spark.sql.catalog.lake.warehouse", WAREHOUSE)
    .getOrCreate()
)
spark.sparkContext.setLogLevel("ERROR")

TABLE_DIR = Path(WAREHOUSE) / "accounts" / "users"


def show(title, rows):
    print(f"-- {title}")
    for r in rows:
        print("  ", r)


def meta_files():
    return sorted(p.name for p in (TABLE_DIR / "metadata").iterdir() if p.suffix in (".json", ".text"))


def data_dirs():
    return sorted(f"{p.name}: {len(list(p.glob('*.parquet')))} файл" for p in (TABLE_DIR / "data").iterdir() if p.is_dir())


# 1. База и пустая таблица с одним partition: первая буква фамилии
spark.sql("CREATE NAMESPACE IF NOT EXISTS lake.accounts")
spark.sql("DROP TABLE IF EXISTS lake.accounts.users")
spark.sql("""CREATE TABLE lake.accounts.users (
    id INT, first_name STRING, last_name STRING, email STRING
) USING iceberg PARTITIONED BY (truncate(1, last_name))""")
show("файлы метаданных после CREATE TABLE", meta_files())
show("data после CREATE TABLE", [p.name for p in TABLE_DIR.iterdir() if p.name == "data"] or ["нет папки data"])

# 2. Десять строк
spark.sql("""INSERT INTO lake.accounts.users VALUES
 (1, 'Anna', 'Ashford', 'anna.ashford@example.com'), (2, 'Benjamin', 'Harper', 'benjamin.harper@example.com'),
 (3, 'Cora', 'Whitmore', 'cora.whitmore@example.com'), (4, 'Daniel', 'Johannsson', 'daniel.johannsson@example.com'),
 (5, 'Elena', 'Jackson', 'elena.jackson@example.com'), (6, 'Frances', 'Middleton', 'frances.middleton@example.com'),
 (7, 'Gus', 'Garner', 'gus.garner@example.com'), (8, 'Hugo', 'Mackenzie', 'hugo.mackenzie@example.com'),
 (9, 'Irene', 'Fenwick', 'irene.fenwick@example.com'), (10, 'Jasmine', 'Sutton', 'jasmine.sutton@example.com')""")
show("файлы метаданных после INSERT", meta_files())
show("папки data по partition", data_dirs())

# 3. Фильтр по фамилии: движок видит только partition M
show("last_name LIKE 'M%'", [tuple(r) for r in spark.sql(
    "SELECT id, last_name FROM lake.accounts.users WHERE last_name LIKE 'M%' ORDER BY id").collect()])
show("таблица .files: partition и число строк", [tuple(r) for r in spark.sql(
    "SELECT partition.last_name_trunc, record_count FROM lake.accounts.users.files ORDER BY 1").collect()])

# 4. snapshot и time travel
snap1 = spark.sql("SELECT snapshot_id FROM lake.accounts.users.snapshots ORDER BY committed_at").first()[0]
spark.sql("""INSERT INTO lake.accounts.users VALUES
 (11, 'Ira', 'Moreau', 'ira.moreau@example.com'), (12, 'Sam', 'Arden', 'sam.arden@example.com')""")
show("snapshot: операции", [r[0] for r in spark.sql(
    "SELECT operation FROM lake.accounts.users.snapshots ORDER BY committed_at").collect()])
show("строк сейчас", [spark.sql("SELECT count(*) FROM lake.accounts.users").first()[0]])
show("строк в первом snapshot (time travel)", [spark.sql(
    f"SELECT count(*) FROM lake.accounts.users VERSION AS OF {snap1}").first()[0]])

# 5. schema evolution: новая колонка без перезаписи файлов
files_before = spark.sql("SELECT count(*) FROM lake.accounts.users.files").first()[0]
spark.sql("ALTER TABLE lake.accounts.users ADD COLUMN country STRING")
files_after = spark.sql("SELECT count(*) FROM lake.accounts.users.files").first()[0]
show("файлов до и после ADD COLUMN", [files_before, files_after])
show("старая строка с новой колонкой", [tuple(r) for r in spark.sql(
    "SELECT id, last_name, country FROM lake.accounts.users WHERE id = 1").collect()])

spark.stop()
shutil.rmtree(WAREHOUSE, ignore_errors=True)
