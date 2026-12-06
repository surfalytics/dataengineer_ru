# Глава 3: snapshot, time travel и отсечение файлов по статистике
import tempfile
from datetime import date
from decimal import Decimal
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog

tmp = tempfile.mkdtemp()
catalog = SqlCatalog("lake", uri=f"sqlite:///{tmp}/catalog.db", warehouse=f"file://{tmp}/warehouse")
catalog.create_namespace("sales")
schema = pa.schema([("product_name", pa.string()), ("sales_amount", pa.decimal128(10, 2)),
                    ("sales_date", pa.date32())])

def batch(items):
    return pa.table({"product_name": [i[0] for i in items],
                     "sales_amount": [Decimal(i[1]) for i in items],
                     "sales_date": [i[2] for i in items]}, schema=schema)

table = catalog.create_table("sales.fashion_sales", schema=schema)
table.append(batch([("Leather Jacket", "249.99", date(2024, 3, 1)), ("Summer Dress", "129.99", date(2024, 3, 3))]))
first = table.current_snapshot().snapshot_id
table.append(batch([("Graphic T-Shirt", "39.99", date(2024, 3, 4)), ("Socks", "9.99", date(2024, 3, 4))]))

print("snapshot:", table.inspect.snapshots().num_rows)
print("сейчас строк:", len(table.scan().to_arrow()))
print("на первом snapshot:", len(table.scan(snapshot_id=first).to_arrow()))  # time travel

# метаданные файлов позволяют пропустить файл, не открывая его
all_files = list(table.scan().plan_files())
need = list(table.scan(row_filter="sales_amount > 200").plan_files())
print("файлов всего:", len(all_files), "| нужно для sales_amount > 200:", len(need))

# schema evolution: старые файлы не переписываются
from pyiceberg.types import DoubleType
with table.update_schema() as update:
    update.add_column("discount", DoubleType())
print("новые столбцы:", [f.name for f in table.schema().fields][-1:], "| discount у старых строк:",
      table.scan().to_arrow()["discount"].to_pylist()[0])
