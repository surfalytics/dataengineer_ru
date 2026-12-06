"""Глава 11: rollback, register_table после потери каталога, проверка файлов, абсолютные пути."""
import os
import shutil
import tempfile
from pathlib import Path

import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog

tmp = tempfile.mkdtemp(prefix="ch11_rec_")
cat = SqlCatalog("local", uri=f"sqlite:///{tmp}/cat.db", warehouse=f"file://{tmp}/wh")
cat.create_namespace("db")
schema = pa.schema([("id", pa.int64()), ("amount", pa.int64())])


def rows(lo, hi):
    return pa.table({"id": list(range(lo, hi)), "amount": [1] * (hi - lo)}, schema=schema)


def path_of(uri):
    return Path(uri.removeprefix("file://"))


def n_rows(t):
    return len(t.scan().to_arrow())


def orphans(t, data_dir):
    referenced = {path_of(p) for p in t.inspect.files().to_pydict()["file_path"]}
    return len([p for p in data_dir.glob("*.parquet") if p not in referenced])


t = cat.create_table("db.sales", schema=schema)
t.append(rows(0, 100))
t.append(rows(100, 200))
good = t.current_snapshot().snapshot_id
t.manage_snapshots().create_tag(good, "quality_ok").commit()  # метка = точка восстановления
t.overwrite(rows(0, 5))  # плохая запись: потеряли почти всё
t.refresh()
print("1. После плохой записи строк:", n_rows(t))

t.manage_snapshots().rollback_to_snapshot(good).commit()
t.refresh()
data_dir = Path(tmp) / "wh" / "db" / "sales" / "data"
print("2. После rollback строк:", n_rows(t), "| snapshot в истории:", len(t.snapshots()), "| файлов на диске:", len(list(data_dir.glob("*.parquet"))), "| из них без ссылок:", orphans(t, data_dir))

bad = [s.snapshot_id for s in t.snapshots() if s.snapshot_id != good]
t.maintenance.expire_snapshots().by_ids(bad).commit()
t.refresh()
print("3. После expire: snapshot", len(t.snapshots()), "| файлов на диске:", len(list(data_dir.glob("*.parquet"))), "| из них без ссылок:", orphans(t, data_dir))

# Потеря каталога: удаляем базу каталога, файлы в хранилище целы.
meta_location = t.metadata_location
os.remove(f"{tmp}/cat.db")
cat2 = SqlCatalog("local2", uri=f"sqlite:///{tmp}/cat_new.db", warehouse=f"file://{tmp}/wh")
cat2.create_namespace("recovered")
r = cat2.register_table("recovered.sales", meta_location)
print("4. После register_table строк:", n_rows(r))

# Проверка: все файлы из метаданных существуют?
def missing(table):
    return [p for p in table.inspect.files().to_pydict()["file_path"] if not path_of(p).exists()]


print("5. Не найдено файлов:", len(missing(r)))
victim = path_of(r.inspect.files().to_pydict()["file_path"][0])
victim.rename(str(victim) + ".lost")
print("   после потери одного файла не найдено:", len(missing(r)))
Path(str(victim) + ".lost").rename(victim)

# Копия хранилища в другое место: метаданные хранят абсолютные пути.
copy_dir = tempfile.mkdtemp(prefix="ch11_copy_")
shutil.copytree(f"{tmp}/wh", f"{copy_dir}/wh")
cat3 = SqlCatalog("local3", uri=f"sqlite:///{copy_dir}/cat.db", warehouse=f"file://{copy_dir}/wh")
cat3.create_namespace("dr")
copy_meta = meta_location.replace(tmp, copy_dir)
d = cat3.register_table("dr.sales", copy_meta)
first_path = d.inspect.files().to_pydict()["file_path"][0]
print("6. Путь файла в копии указывает на исходное место:", first_path.startswith(f"file://{tmp}"))
shutil.rmtree(f"{tmp}/wh")  # исходная область недоступна (авария региона)
try:
    n_rows(d)
    print("   чтение копии: работает")
except Exception as e:
    print("   чтение копии после потери исходной области: ошибка", type(e).__name__)
