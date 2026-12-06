"""Глава 15: автоматическая проверка data products на общие стандарты.

Идея federated computational governance: правила пишет общая группа,
а проверяет их автоматика платформы. Здесь «платформа» — DuckDB и несколько правил.
"""
import re

import duckdb

STANDARDS = {
    "required_metadata": ["owner", "description", "sla_hours"],
    "id_name": "customer_id",
    "date_re": r"^\d{4}-\d{2}-\d{2}$",
    "email_re": r"[^@\s]+@[^@\s]+\.[a-z]+",
    "countries": {"United States", "India", "United Kingdom"},  # business glossary Country
}

con = duckdb.connect()
con.sql("""
CREATE TABLE sales_orders AS
SELECT * FROM (VALUES
  (1, '2024-05-01', 'United States', 120.5),
  (2, '2024-05-02', 'India', 80.0),
  (3, '2024-05-02', 'United Kingdom', 45.9)
) t(customer_id, order_date, country, amount)
""")
con.sql("""
CREATE TABLE marketing_top_artists AS
SELECT * FROM (VALUES
  (10, '01/05/2024', 'USA', 'taylor@example.com'),
  (11, '02/05/2024', 'India', 'n/a')
) t(customer_key, report_date, country, contact)
""")

# Каталог: метаданные, которые вводят владельцы data products
catalog = {
    "sales_orders": {"owner": "sales-team", "description": "Заказы по дням", "sla_hours": 24, "pii": False},
    "marketing_top_artists": {"owner": "marketing-team", "description": "Топ артистов", "pii": False},
}

ID_VARIANTS = re.compile(r"^(cust|customer)[_-]?(id|key|identifier)$")


def check(product, meta):
    problems = []
    for key in STANDARDS["required_metadata"]:
        if key not in meta:
            problems.append(f"нет метаданных: {key}")
    cols = con.sql(
        f"SELECT column_name, data_type FROM information_schema.columns WHERE table_name = '{product}'"
    ).fetchall()
    for name, dtype in cols:
        if ID_VARIANTS.match(name) and name != STANDARDS["id_name"]:
            problems.append(f"столбец {name} должен называться {STANDARDS['id_name']}")
        if name.endswith("_date"):
            bad = con.sql(
                f"SELECT count(*) FROM {product} WHERE NOT regexp_matches({name}, '{STANDARDS['date_re']}')"
            ).fetchone()[0]
            if bad:
                problems.append(f"{name}: {bad} значений не в формате YYYY-MM-DD")
        if name == "country":
            vals = {r[0] for r in con.sql(f"SELECT DISTINCT country FROM {product}").fetchall()}
            for v in sorted(vals - STANDARDS["countries"]):
                problems.append(f"country: значения «{v}» нет в glossary")
        if dtype == "VARCHAR" and not meta.get("pii", False):
            hits = con.sql(
                f"SELECT count(*) FROM {product} WHERE regexp_matches({name}, '{STANDARDS['email_re']}')"
            ).fetchone()[0]
            if hits:
                problems.append(f"{name}: найден PII (email), {hits} строк")
    return problems


for product, meta in catalog.items():
    problems = check(product, meta)
    print(f"{product}: {'OK' if not problems else 'НАРУШЕНИЙ ' + str(len(problems))}")
    for p in problems:
        print("  -", p)
