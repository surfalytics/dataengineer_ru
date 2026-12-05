import duckdb
import yaml

# Четыре вида ожиданий consumer: schema, semantics, SLA, PII
CONTRACT = yaml.safe_load("""
dataset: customers
owner: team-app
downstream: [cfo_dashboard, churn_model]
schema:
  customer_id: {type: VARCHAR, length: 6}
  email: {type: VARCHAR}
  customer_name: {type: VARCHAR}
semantics:
  email: {must_contain: "@"}
sla:
  table: signup_events
  min_events_per_hour: 1000
pii:
  customer_name: {must_be_masked: true}
""")

con = duckdb.connect()
con.execute("""
CREATE TABLE customers AS
SELECT * FROM (VALUES
  ('C00001', 'ann@example.com', 'A*** ***'),
  ('C00002', 'bob.example.com', 'B*** ***'),
  ('C3',     'eva@example.com', 'Eva Stone'),
  ('C00004', 'kim@example.com', 'K*** ***')
) t(customer_id, email, customer_name)
""")
con.execute("""
CREATE TABLE signup_events AS
SELECT * FROM (VALUES
  (TIMESTAMP '2025-03-01 09:00:00', 1450), (TIMESTAMP '2025-03-01 10:00:00', 1320),
  (TIMESTAMP '2025-03-01 11:00:00', 410),  (TIMESTAMP '2025-03-01 12:00:00', 1280)
) t(hour, events)
""")

violations = []  # журнал нарушений: что, где, сколько, кто отвечает, кого заденет


def log(kind, rule, rows):
    if rows:
        violations.append((kind, rule, rows))


def count(sql):
    return con.execute(sql).fetchone()[0]


for col, rule in CONTRACT["schema"].items():
    actual = con.execute("SELECT data_type FROM information_schema.columns "
                         f"WHERE table_name = 'customers' AND column_name = '{col}'").fetchone()
    log("schema", f"{col}: тип {rule['type']}", 0 if actual and actual[0] == rule["type"] else 1)
    if "length" in rule:
        log("schema", f"{col}: длина {rule['length']}",
            count(f"SELECT count(*) FROM customers WHERE length({col}) <> {rule['length']}"))
for col, rule in CONTRACT["semantics"].items():
    log("semantics", f"{col} содержит «{rule['must_contain']}»",
        count(f"SELECT count(*) FROM customers WHERE position('{rule['must_contain']}' IN {col}) = 0"))
sla = CONTRACT["sla"]
log("sla", f"{sla['table']}: не меньше {sla['min_events_per_hour']} событий в час",
    count(f"SELECT count(*) FROM {sla['table']} WHERE events < {sla['min_events_per_hour']}"))
for col, rule in CONTRACT["pii"].items():
    log("pii", f"{col} скрыт маской",
        count(f"SELECT count(*) FROM customers WHERE {col} NOT LIKE '%***%'"))

print(f"Набор {CONTRACT['dataset']}, владелец {CONTRACT['owner']}")
for kind, rule, rows in violations:
    print(f"  [{kind}] {rule}: нарушений {rows}")
print(f"Всего нарушений: {sum(r for _, _, r in violations)}. "
      f"Заденет: {', '.join(CONTRACT['downstream'])}")
