import duckdb
import jsonschema
import yaml

AS_OF = "2025-06-30"  # «сегодня» для правила max: today. Фиксируем дату, чтобы вывод не менялся

SPEC = yaml.safe_load("""
spec-version: 1.0.0
name: deals-contract
namespace: sales
dataAssetResourceName: duckdb://memory/deals
doc: Сделки из CRM. Одна строка — одна сделка.
owner: {name: Sales Ops, email: sales-ops@example.com}
schema:
  deal_id:     {type: INTEGER, nullable: false, unique: true}
  stage:       {type: VARCHAR, nullable: false, enum: [new, won, lost]}
  amount_usd:  {type: DOUBLE,  nullable: false, min: 0}
  owner_email: {type: VARCHAR, nullable: true, max_null_share: 0.3}
  closed_at:   {type: DATE,    nullable: true, max: today}
""")

# Схема самой спецификации: управление контрактом + версия по semver
SPEC_SCHEMA = {
    "type": "object",
    "required": ["spec-version", "name", "namespace", "dataAssetResourceName", "doc", "owner", "schema"],
    "properties": {
        "spec-version": {"type": "string", "pattern": r"^\d+\.\d+\.\d+$"},
        "owner": {"type": "object", "required": ["name", "email"]},
    },
}


def check_spec(spec):
    return [e.message for e in jsonschema.Draft202012Validator(SPEC_SCHEMA).iter_errors(spec)]


def check_schema(con, table, spec):
    actual = dict(con.execute("SELECT column_name, data_type FROM information_schema.columns "
                              "WHERE table_name = ?", [table]).fetchall())
    out = []
    for col, rule in spec["schema"].items():
        if col not in actual:
            out.append(f"нет колонки {col}")
        elif actual[col] != rule["type"]:
            out.append(f"{col}: тип {actual[col]}, ожидали {rule['type']}")
    out += [f"лишняя колонка {c}" for c in actual if c not in spec["schema"]]
    return out


def check_semantics(con, table, spec):
    out = []
    total = con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
    for col, r in spec["schema"].items():
        rules = {}
        if r.get("nullable") is False:
            rules["NULL"] = f"{col} IS NULL"
        if "min" in r:
            rules[f"меньше {r['min']}"] = f"{col} < {r['min']}"
        if r.get("max") == "today":
            rules["позже сегодня"] = f"{col} > DATE '{AS_OF}'"
        if "enum" in r:
            vals = ", ".join(f"'{v}'" for v in r["enum"])
            rules["вне списка"] = f"{col} NOT IN ({vals})"
        for label, cond in rules.items():
            n = con.execute(f"SELECT count(*) FROM {table} WHERE {cond}").fetchone()[0]
            if n:
                out.append(f"{col}: {n} строк, {label}")
        if r.get("unique"):
            n = con.execute(f"SELECT count(*) - count(DISTINCT {col}) FROM {table}").fetchone()[0]
            if n:
                out.append(f"{col}: {n} дублей")
        if "max_null_share" in r:
            share = con.execute(f"SELECT count(*) FILTER (WHERE {col} IS NULL) / count(*) FROM {table}").fetchone()[0]
            if share > r["max_null_share"]:
                out.append(f"{col}: доля NULL {share:.2f} больше {r['max_null_share']}")
    return out


con = duckdb.connect()
con.execute("""CREATE TABLE deals_ok AS
SELECT deal_id, stage, CAST(amount_usd AS DOUBLE) AS amount_usd, owner_email, closed_at FROM (VALUES
  (1, 'won', 12000.0, 'ann@example.com', DATE '2025-06-01'),
  (2, 'new', 5000.0, 'bob@example.com', NULL),
  (3, 'lost', 800.0, NULL, DATE '2025-06-10'),
  (4, 'won', 2500.0, 'dan@example.com', DATE '2025-06-20')
) t(deal_id, stage, amount_usd, owner_email, closed_at)""")
# CRM поменял тип суммы на текст и добавил колонку
con.execute("CREATE TABLE deals_drift AS SELECT *, CAST(amount_usd AS VARCHAR) AS amount_usd2, 'EUR' AS currency FROM deals_ok")
con.execute("ALTER TABLE deals_drift DROP COLUMN amount_usd")
con.execute("ALTER TABLE deals_drift RENAME COLUMN amount_usd2 TO amount_usd")
# Схема та же, а значения плохие
con.execute("""CREATE TABLE deals_bad AS
SELECT deal_id, stage, CAST(amount_usd AS DOUBLE) AS amount_usd, owner_email, closed_at FROM (VALUES
  (1, 'won', 12000.0, 'ann@example.com', DATE '2025-06-01'),
  (2, 'WON', -300.0, NULL, DATE '2027-01-01'),
  (2, 'new', NULL, NULL, NULL)
) t(deal_id, stage, amount_usd, owner_email, closed_at)""")

print("спецификация:", check_spec(SPEC) or "OK")
print("без owner:   ", check_spec({k: v for k, v in SPEC.items() if k != "owner"}))
for table in ["deals_ok", "deals_drift", "deals_bad"]:
    problems = check_schema(con, table, SPEC) or check_semantics(con, table, SPEC)
    print(f"{table}: {'OK' if not problems else 'НАРУШЕНИЯ'}")
    for p in problems:
        print("  -", p)
