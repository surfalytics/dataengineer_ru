"""Глава 11: data probe на границе стадий data factory (circuit breaker).

Контракт на таблицу orders проверяется после загрузки.
Если есть нарушения, публикация не запускается.
"""
import datetime as dt

import duckdb

CONTRACT = {
    "columns": {"order_id": "BIGINT", "customer_id": "BIGINT", "amount": "DOUBLE", "created_at": "DATE"},
    "amount_range": (0, 10_000),
    "max_age_days": 1,
}


def load(con, rows):
    con.execute("CREATE OR REPLACE TABLE orders (order_id BIGINT, customer_id BIGINT, amount DOUBLE, created_at DATE)")
    con.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", rows)


def probe(con, today):
    """Возвращает список нарушений контракта. Пустой список значит: можно идти дальше."""
    problems = []
    actual = dict(con.execute(
        "SELECT column_name, data_type FROM information_schema.columns WHERE table_name = 'orders'").fetchall())
    if actual != CONTRACT["columns"]:
        problems.append(f"схема не совпадает: {actual}")
    dup = con.execute("SELECT count(*) - count(DISTINCT order_id) FROM orders").fetchone()[0]
    if dup:
        problems.append(f"дубли order_id: {dup}")
    nulls = con.execute("SELECT count(*) FROM orders WHERE customer_id IS NULL").fetchone()[0]
    if nulls:
        problems.append(f"customer_id пустой в {nulls} строках")
    lo, hi = CONTRACT["amount_range"]
    bad = con.execute("SELECT count(*) FROM orders WHERE amount < ? OR amount > ?", [lo, hi]).fetchone()[0]
    if bad:
        problems.append(f"amount вне диапазона {lo}..{hi}: {bad} строк")
    newest = con.execute("SELECT max(created_at) FROM orders").fetchone()[0]
    if newest < today - dt.timedelta(days=CONTRACT["max_age_days"]):
        problems.append(f"данные устарели: последний заказ {newest}")
    return problems


def run(title, rows, today):
    print(title)
    con = duckdb.connect()
    load(con, rows)
    problems = probe(con, today)
    if problems:
        print("  circuit breaker: публикация остановлена")
        for p in problems:
            print("   -", p)
    else:
        print("  probe пройден: публикация запущена")


TODAY = dt.date(2026, 12, 1)
good = [(1, 10, 25.0, dt.date(2026, 12, 1)), (2, 11, 40.5, dt.date(2026, 12, 1))]
bad = [(1, 10, 25.0, dt.date(2026, 11, 20)), (1, None, -5.0, dt.date(2026, 11, 20))]
run("Партия 1 (хорошая):", good, TODAY)
run("Партия 2 (плохая):", bad, TODAY)
