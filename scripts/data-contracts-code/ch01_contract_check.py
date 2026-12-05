import duckdb
import yaml

CONTRACT = yaml.safe_load("""
dataset: visits
owner: team-app
columns:
  visit_id:         {type: INTEGER, unique: true}
  customer_id:      {type: INTEGER, required: true}
  duration_seconds: {type: INTEGER, required: true, min: 0, max: 86400}
  source:           {type: VARCHAR, allowed: [web, ios, android]}
""")


def check_schema(con, table, contract):
    """Сравнивает колонки таблицы с контрактом."""
    actual = dict(con.execute(f"SELECT column_name, data_type FROM information_schema.columns "
                              f"WHERE table_name = '{table}'").fetchall())
    problems = []
    for col, rule in contract["columns"].items():
        if col not in actual:
            problems.append(f"нет колонки {col}")
        elif actual[col] != rule["type"]:
            problems.append(f"колонка {col}: тип {actual[col]}, ожидали {rule['type']}")
    for col in actual:
        if col not in contract["columns"]:
            problems.append(f"лишняя колонка {col}")
    return problems


def check_values(con, table, contract):
    """Проверяет значения: пропуски, диапазон, список значений, уникальность."""
    problems = []
    for col, rule in contract["columns"].items():
        checks = {}
        if rule.get("required"):
            checks["пропуск (NULL)"] = f"{col} IS NULL"
        if "min" in rule:
            checks[f"меньше {rule['min']}"] = f"{col} < {rule['min']}"
        if "max" in rule:
            checks[f"больше {rule['max']}"] = f"{col} > {rule['max']}"
        if "allowed" in rule:
            values = ", ".join(f"'{v}'" for v in rule["allowed"])
            checks["значение вне списка"] = f"{col} NOT IN ({values})"
        for label, cond in checks.items():
            n = con.execute(f"SELECT count(*) FROM {table} WHERE {cond}").fetchone()[0]
            if n:
                problems.append(f"{col}: {n} строк, {label}")
        if rule.get("unique"):
            n = con.execute(f"SELECT count(*) - count(DISTINCT {col}) FROM {table}").fetchone()[0]
            if n:
                problems.append(f"{col}: {n} дублей")
    return problems


con = duckdb.connect()
con.execute("""
CREATE TABLE visits_ok AS
SELECT * FROM (VALUES
  (1, 10, 35, 'web'), (2, 11, 12, 'ios'), (3, 12, 600, 'android'), (4, 10, 20, 'web')
) t(visit_id, customer_id, duration_seconds, source)
""")
con.execute("""
CREATE TABLE visits_bad AS
SELECT * FROM (VALUES
  (1, 10, 35, 'web'), (2, NULL, 12, 'ios'), (3, 12, -5, 'tv'), (3, 13, 90000, 'web')
) t(visit_id, customer_id, duration_seconds, source)
""")
# Команда приложения переименовала колонку: duration_seconds -> duration_ms
con.execute("CREATE TABLE visits_renamed AS "
            "SELECT visit_id, customer_id, duration_seconds * 1000 AS duration_ms, source FROM visits_ok")

for table in ["visits_ok", "visits_bad", "visits_renamed"]:
    problems = check_schema(con, table, CONTRACT)
    if not problems:  # значения проверяем, только если схема совпала
        problems = check_values(con, table, CONTRACT)
    print(f"{table}: {'OK' if not problems else 'НАРУШЕНИЯ'}")
    for p in problems:
        print("  -", p)
