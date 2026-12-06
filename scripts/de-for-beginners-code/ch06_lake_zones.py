import tempfile
from pathlib import Path

import duckdb

lake = Path(tempfile.mkdtemp(prefix="lake-"))
raw = lake / "raw-zone" / "web-orders" / "2025-05-01"
cleansed = lake / "cleansed-zone" / "web-orders"
curated = lake / "curated-zone" / "reports"
for folder in (raw, cleansed, curated):
    folder.mkdir(parents=True)

# 1. Raw zone: пишем как пришло, вместе с грязью
lines = [
    '{"order_id": 1, "day": "2025-05-01", "product": "Cupcakes", "qty": 2, "amount": "50.00"}',
    '{"order_id": 2, "day": "01/05/2025", "product": " cupcakes", "qty": 1, "amount": "25.00"}',
    '{"order_id": 2, "day": "01/05/2025", "product": " cupcakes", "qty": 1, "amount": "25.00"}',
    '{"order_id": 3, "day": "2025-05-01", "product": "Donuts", "qty": null, "amount": "30.00"}',
    '{"order_id": 4, "day": "2025-05-01", "product": "Donuts", "qty": 2, "amount": "60.00"}',
]
(raw / "orders.json").write_text("\n".join(lines) + "\n")

con = duckdb.connect()

# 2. Cleansed zone: схему задаём при чтении, чистим даты, дубли и пропуски
schema = "{'order_id': 'INT', 'day': 'VARCHAR', 'product': 'VARCHAR', 'qty': 'INT', 'amount': 'VARCHAR'}"
con.execute(f"""
    COPY (
        SELECT DISTINCT order_id,
               coalesce(try_strptime(day, '%Y-%m-%d'), try_strptime(day, '%d/%m/%Y'))::DATE AS order_date,
               lower(trim(product)) AS product,
               qty,
               amount::DECIMAL(8, 2) AS amount
        FROM read_json('{raw}/orders.json', columns={schema})
        WHERE qty IS NOT NULL
    ) TO '{cleansed}/orders.parquet' (FORMAT parquet)
""")

# 3. Curated zone: готовая сводка для отчётов
con.execute(f"""
    COPY (
        SELECT product, CAST(SUM(qty) AS INT) AS items, SUM(amount) AS revenue
        FROM read_parquet('{cleansed}/orders.parquet')
        GROUP BY product ORDER BY product
    ) TO '{curated}/sales_by_product.parquet' (FORMAT parquet)
""")

print("Файлы в озере:")
for path in sorted(lake.rglob("*.*")):
    print(" ", path.relative_to(lake))

print("Curated zone:")
for row in con.execute(f"SELECT * FROM read_parquet('{curated}/sales_by_product.parquet') ORDER BY product").fetchall():
    print(" ", row)

# 4. Schema-on-read: те же сырые файлы, другая схема под другую задачу
analyst = con.execute(
    f"SELECT SUM(amount) FROM read_json('{raw}/orders.json', columns={{'order_id': 'INT', 'amount': 'DOUBLE'}})"
).fetchone()[0]
print("Сумма по сырым строкам (с дублями и пропусками):", analyst)
