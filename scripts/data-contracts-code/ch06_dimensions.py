import duckdb
import yaml

# Контракт: правила проверки, по одному на каждое измерение качества (DAMA)
CONTRACT = yaml.safe_load("""
dataset: orders
owner: team-delivery
rules:
  - {dimension: validity,       name: заказ в рабочие часы,  ok: "order_hour BETWEEN 9 AND 18"}
  - {dimension: completeness,   name: полная дата рождения,  ok: "regexp_matches(birth_date, '^\\\\d{4}-\\\\d{2}-\\\\d{2}$')"}
  - {dimension: consistency,    name: код магазина из 3 цифр, ok: "regexp_matches(store_code, '^\\\\d{3}$')"}
  - {dimension: integrity,      name: город в своей стране,  ok: "NOT (city = 'San Francisco' AND country <> 'USA')"}
  - {dimension: timeliness,     name: данные не позже 1 дня, ok: "received_at - event_date <= 1"}
  - {dimension: currency,       name: обновлено за 30 дней,  ok: "DATE '2026-01-10' - refreshed_at <= 30"}
  - {dimension: reasonableness, name: месяц от 1 до 12,      ok: "delivery_month BETWEEN 1 AND 12"}
  - {dimension: uniqueness,     name: order_id уникален,     ok: "id_count = 1"}
  - {dimension: accuracy,       name: возраст 21+ (США),     ok: "age >= 21"}
""")

con = duckdb.connect()
con.execute("""
CREATE TABLE orders AS SELECT * FROM (VALUES
  (1,  '1990-05-17', 35, 'Berlin',        'Germany', 10,  3, '101', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (2,  '1988-02-03', 37, 'San Francisco', 'USA',     14,  5, '102', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (3,  '1992-07',    33, 'Berlin',        'Germany', 11,  6, '101', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (4,  '2006-01-20', 19, 'Austin',        'USA',     12,  2, '103', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (5,  '1985-09-09', 40, 'San Francisco', 'Germany', 15,  8, '102', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (6,  '1991-03-30', 34, 'Austin',        'USA',      3, 11, '103', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (7,  '1979-12-01', 46, 'Berlin',        'Germany', 16, 13, '101', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (8,  '1995-04-12', 30, 'Austin',        'USA',     13,  4, 'B-7', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (2,  '1988-02-03', 37, 'San Francisco', 'USA',     14,  5, '102', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (10, '1993-08-25', 32, 'Berlin',        'Germany', 17,  9, '101', DATE '2026-01-08', DATE '2026-01-12', DATE '2026-01-12'),
  (11, '1987-06-14', 38, 'Austin',        'USA',     10,  1, '103', DATE '2026-01-08', DATE '2026-01-09', DATE '2025-10-01')
) t(order_id, birth_date, age, city, country, order_hour, delivery_month, store_code,
    event_date, received_at, refreshed_at)
""")
# Для правила уникальности считаем, сколько раз встречается order_id
con.execute("CREATE VIEW checked AS SELECT *, count(*) OVER (PARTITION BY order_id) AS id_count FROM orders")

print(f"{'dimension':<15}{'правило':<28}{'нарушений':<10}строки (order_id)")
for r in CONTRACT["rules"]:
    # Нарушение = условие ложно или неизвестно (NULL)
    ids = [x[0] for x in con.execute(
        f"SELECT order_id FROM checked WHERE NOT coalesce({r['ok']}, false) ORDER BY order_id").fetchall()]
    print(f"{r['dimension']:<15}{r['name']:<28}{len(ids):<10}{ids}")
