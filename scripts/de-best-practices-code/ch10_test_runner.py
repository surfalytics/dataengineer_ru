"""Глава 10: мини-фреймворк тестов данных. Запускает все тесты, группирует провалы по тяжести."""
import duckdb

con = duckdb.connect()
con.execute("""
CREATE TABLE orders AS
SELECT i AS order_id,
       CASE WHEN i % 250 = 0 THEN NULL ELSE 1 + i % 120 END AS customer_id,
       CASE WHEN i % 400 = 0 THEN -5.0 ELSE round(1 + (i * 37 % 500) / 10.0, 2) END AS amount,
       CASE WHEN i % 90 = 0 THEN 'unknown'
            WHEN i % 3 = 0 THEN 'paid' WHEN i % 3 = 1 THEN 'new' ELSE 'shipped' END AS status
FROM generate_series(1, 1000) t(i)
""")
con.execute("INSERT INTO orders VALUES (10, 5, 20.0, 'paid')")  # дубль ключа

# (имя, тяжесть, SQL: сколько плохих строк)
TESTS = [
    ("pre: таблица не пуста", "fatal", "SELECT CASE WHEN count(*) = 0 THEN 1 ELSE 0 END FROM orders"),
    ("order_id уникален", "fatal", "SELECT count(*) - count(DISTINCT order_id) FROM orders"),
    ("customer_id не пуст", "recoverable", "SELECT count(*) FROM orders WHERE customer_id IS NULL"),
    ("amount больше 0", "recoverable", "SELECT count(*) FROM orders WHERE amount <= 0"),
    ("status из словаря", "warning",
     "SELECT count(*) FROM orders WHERE status NOT IN ('new', 'paid', 'shipped')"),
]

results = []
for name, severity, sql in TESTS:           # не останавливаемся на первом провале
    bad = con.execute(sql).fetchone()[0]
    results.append((name, severity, bad))
    print(f"{'PASS' if bad == 0 else 'FAIL':4}  {severity:11}  {bad:3}  {name}")

failed = [r for r in results if r[2] > 0]
for level in ("fatal", "recoverable", "warning"):
    print(level, "->", sum(1 for r in failed if r[1] == level), "тестов провалено")
print("вердикт:", "СТОП" if any(r[1] == "fatal" for r in failed) else "ДАЛЬШЕ")
