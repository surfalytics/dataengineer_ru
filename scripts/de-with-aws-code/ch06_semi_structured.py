"""Глава 6: полуструктурированные данные. JSON с разными полями читается в одну таблицу."""
import json
import os
import tempfile

import duckdb

items = [
    {"sku": 10001, "name": "Батарейки AA", "price": 12.78,
     "category": [{"id": 5443, "name": "Home Goods"}], "manufacturer": "Duracell"},
    {"sku": 10002, "name": "Джинсы 505", "type": "Clothing", "price": 39.99,
     "category": [{"id": 3821, "name": "Jeans"}, {"id": 6298, "name": "Men's Fashion"}],
     "size": [{"id": 101, "waist": 32, "length": 32}, {"id": 102, "waist": 30, "length": 32}],
     "manufacturer": "Levi"},
]

with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "products.json")
    with open(path, "w") as f:
        json.dump(items, f)
    con = duckdb.connect()
    # DuckDB объединяет поля всех записей: чего нет у записи, будет NULL
    cols = con.sql(f"DESCRIBE SELECT sku, type, size FROM read_json('{path}')").fetchall()
    print([(c[0], c[1]) for c in cols])
    rows = con.sql(f"""
        SELECT sku, price, type, len(category) AS n_categories, len(size) AS n_sizes
        FROM read_json('{path}') ORDER BY sku
    """).fetchall()
    print("sku, price, type, n_categories, n_sizes")
    for r in rows:
        print(r)
