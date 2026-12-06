"""Глава 7: оптимистическая фиксация. Второй писатель видит старое состояние, клиент повторяет попытку."""
import logging
import tempfile

import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog

work = tempfile.mkdtemp()
catalog = SqlCatalog("demo", uri=f"sqlite:///{work}/catalog.db",
                     warehouse=f"file://{work}/warehouse")
catalog.create_namespace("sales")
batch = pa.table({"id": [1, 2], "amount": [5.0, 7.5]})
catalog.create_table("sales.orders", schema=batch.schema)

# Два писателя загрузили таблицу в одном и том же состоянии
writer_a = catalog.load_table("sales.orders")
writer_b = catalog.load_table("sales.orders")

# Ловим предупреждения клиента, чтобы увидеть повтор фиксации
retries = []


class Catch(logging.Handler):
    def emit(self, record):
        if "Commit failed" in record.getMessage():
            retries.append(record.getMessage())


logging.getLogger().addHandler(Catch())

writer_a.append(batch)
print("писатель A зафиксировал изменение")
writer_b.append(batch)  # B держит старое состояние: каталог отклонит первую попытку
print("писатель B зафиксировал изменение")
print("отклонённых попыток у B:", len(retries))

final = catalog.load_table("sales.orders")
print("строк в таблице:", final.scan().to_arrow().num_rows)
print("snapshot в истории:", len(final.snapshots()))
