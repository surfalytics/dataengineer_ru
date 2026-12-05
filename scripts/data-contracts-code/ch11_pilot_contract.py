import duckdb
import yaml

CONTRACT = yaml.safe_load("""
dataset: shipping_cost_ledger
owner: team-logistics-ops
consumer: finance
freshness_hours: 24
columns:
  entry_id:    {type: INTEGER, unique: true}
  shipment_id: {type: INTEGER, required: true}
  cost_usd:    {type: DOUBLE, required: true, min: 0, max: 1000000}
  currency:    {type: VARCHAR, allowed: [USD, EUR]}
""")

con = duckdb.connect()
con.execute("""
CREATE TABLE ledger AS
SELECT * FROM (VALUES
  (1, 101, 250.0,  'USD', TIMESTAMP '2026-01-15 02:00'),
  (2, 102, 80.5,   'EUR', TIMESTAMP '2026-01-15 02:00'),
  (3, NULL, 410.0, 'USD', TIMESTAMP '2026-01-15 02:00'),
  (4, 104, -35.0,  'USD', TIMESTAMP '2026-01-15 02:00'),
  (5, 105, 99.0,   'GBP', TIMESTAMP '2026-01-15 02:00'),
  (5, 106, 120.0,  'USD', TIMESTAMP '2026-01-14 02:00')
) t(entry_id, shipment_id, cost_usd, currency, loaded_at)
""")
NOW = "TIMESTAMP '2026-01-15 08:00'"

rules = []  # (название правила, условие нарушения)
for col, r in CONTRACT["columns"].items():
    if r.get("required"):
        rules.append((f"{col}: не NULL", f"{col} IS NULL"))
    if "min" in r:
        rules.append((f"{col} >= {r['min']}", f"{col} < {r['min']}"))
    if "allowed" in r:
        vals = ", ".join(f"'{v}'" for v in r["allowed"])
        rules.append((f"{col} in {r['allowed']}", f"{col} NOT IN ({vals})"))
    if r.get("unique"):
        rules.append((f"{col}: уникален", f"{col} IN (SELECT {col} FROM ledger GROUP BY {col} HAVING count(*) > 1)"))
hours = CONTRACT["freshness_hours"]
rules.append((f"свежесть: не старше {hours} ч", f"loaded_at < {NOW} - INTERVAL {hours} HOUR"))

total = 0
for name, bad in rules:
    ids = [r[0] for r in con.execute(f"SELECT entry_id FROM ledger WHERE {bad} ORDER BY loaded_at, entry_id, shipment_id").fetchall()]
    total += len(ids)
    print(f"{'FAIL' if ids else 'ok  '} {name:<36} строк: {len(ids)}")
print(f"Всего нарушений: {total}. Контракт {CONTRACT['dataset']} {'не выполнен' if total else 'выполнен'}.")
