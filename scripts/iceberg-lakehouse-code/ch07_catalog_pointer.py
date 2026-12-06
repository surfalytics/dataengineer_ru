"""Глава 7: каталог хранит имя таблицы и ссылку на текущий файл метаданных."""
import os
import sqlite3
import tempfile

import duckdb
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog

work = tempfile.mkdtemp()
catalog = SqlCatalog("demo", uri=f"sqlite:///{work}/catalog.db",
                     warehouse=f"file://{work}/warehouse")

# Пространства имён и три таблицы, как на рисунке книги
data = pa.table({"id": [1, 2, 3], "amount": [10.0, 20.0, 30.0]})
for ns in ("marketing", "accounting"):
    catalog.create_namespace(ns)
for name in ("marketing.ad_clicks", "marketing.form_clicks", "accounting.invoices"):
    catalog.create_table(name, schema=data.schema)
print("namespaces:", sorted(catalog.list_namespaces()))
print("marketing:", sorted(catalog.list_tables("marketing")))


def pointers():
    """Что лежит в самом каталоге: имя таблицы и версия файла метаданных."""
    rows = sqlite3.connect(f"{work}/catalog.db").execute(
        "select table_namespace, table_name, metadata_location, previous_metadata_location "
        "from iceberg_tables order by 1, 2").fetchall()
    for ns, name, cur, prev in rows:
        prev_v = os.path.basename(prev).split("-")[0] if prev else "-"
        print(f"{ns}.{name}: текущий v{os.path.basename(cur).split('-')[0]}, прошлый {prev_v}")


pointers()

# Фиксация изменения: данные записаны, каталог переключил ссылку на новый файл
table = catalog.load_table("marketing.ad_clicks")
table.append(data)
print("после append:")
pointers()

# Движок получает ссылку от каталога и читает таблицу
rows = table.scan().to_arrow()
print(duckdb.sql("select count(*) as n, sum(amount) as total from rows").fetchall())
