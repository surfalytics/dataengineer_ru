"""Проверка data contract в pull request: шаги 5-7 workflow из главы 4.
Контракт лежит как YAML. Изменение схемы применяем к копии таблицы в DuckDB
и сравниваем результат с контрактом. Решение: block (hard failure) или alert (soft failure)."""
import duckdb
import yaml

CONTRACT = yaml.safe_load("""
dataset: orders
owner: team-checkout
consumers: [analytics, ml-fraud]
on_violation: block          # по умолчанию нарушение останавливает слияние
on_hotfix: alert             # при срочном исправлении только уведомляем
columns:
  order_id:    BIGINT
  customer_id: BIGINT
  amount:      DECIMAL(10,2)
  status:      VARCHAR
""")

con = duckdb.connect()
con.execute("CREATE TABLE orders (order_id BIGINT, customer_id BIGINT, amount DECIMAL(10,2), status VARCHAR)")


def schema_after(migration):
    """Применяет изменение к копии таблицы и возвращает схему {колонка: тип}."""
    con.execute("DROP TABLE IF EXISTS orders_pr")
    con.execute("CREATE TABLE orders_pr AS SELECT * FROM orders")
    con.execute(migration.replace("orders", "orders_pr"))
    rows = con.execute("SELECT column_name, data_type FROM information_schema.columns "
                       "WHERE table_name = 'orders_pr' ORDER BY ordinal_position").fetchall()
    return dict(rows)


def check_pr(title, migration, labels=()):
    actual = schema_after(migration)
    violations = []
    for col, typ in CONTRACT["columns"].items():
        if col not in actual:
            violations.append(f"колонка {col} пропала или переименована")
        elif actual[col] != typ:
            violations.append(f"колонка {col}: тип {actual[col]}, в контракте {typ}")
    # новые колонки контракт не ломают: это additive change
    if not violations:
        decision = "pass"
    else:
        decision = CONTRACT["on_hotfix"] if "hotfix" in labels else CONTRACT["on_violation"]
    print(f"PR «{title}» -> {decision}")
    for v in violations:
        print(f"  - {v}")
    if violations:
        print(f"  уведомить: {CONTRACT['owner']}, {', '.join(CONTRACT['consumers'])}")


check_pr("добавить колонку", "ALTER TABLE orders ADD COLUMN channel VARCHAR")
check_pr("amount в копейки", "ALTER TABLE orders RENAME COLUMN amount TO amount_cents")
check_pr("amount в копейки (hotfix)", "ALTER TABLE orders RENAME COLUMN amount TO amount_cents", labels=("hotfix",))
