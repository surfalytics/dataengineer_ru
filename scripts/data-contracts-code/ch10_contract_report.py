import duckdb
import yaml

CONTRACT = yaml.safe_load("""
asset: app.orders
owner: team-app
notify_on_change: [analytics, bi, ml]
rules:
  - name: order_date_filled
    where: order_date IS NULL
  - name: promo_valid_at_order_time
    where: promo_code IS NOT NULL AND promo_expiry_date < order_date
""")

con = duckdb.connect()
con.execute("""
CREATE TABLE orders AS
SELECT * FROM (VALUES
  (1, DATE '2026-03-01', 'SPRING',  DATE '2026-03-31'),
  (2, DATE '2026-03-02', NULL,      NULL),
  (3, DATE '2026-04-05', 'SPRING',  DATE '2026-03-31'),
  (4, DATE '2026-04-06', 'WELCOME', DATE '2026-12-31'),
  (5, DATE '2026-04-07', 'SPRING',  DATE '2026-03-31')
) t(order_id, order_date, promo_code, promo_expiry_date)
""")

violations = {}
for rule in CONTRACT["rules"]:
    ids = [r[0] for r in con.execute(
        f"SELECT order_id FROM orders WHERE {rule['where']} ORDER BY order_id").fetchall()]
    if ids:
        violations[rule["name"]] = ids

print(f"Контракт {CONTRACT['asset']}, владелец {CONTRACT['owner']}")
if not violations:
    print("Нарушений нет")
for name, ids in violations.items():
    print(f"НАРУШЕНИЕ {name}: строк {len(ids)}, order_id {ids}")
if violations:
    print("Сообщить командам:", ", ".join(CONTRACT["notify_on_change"]))
