"""Глава 7: Jinja, макросы и var на DuckDB. Печатает только стабильные строки."""
import os
import shutil
from pathlib import Path

import duckdb
from dbt.cli.main import dbtRunner

HERE = Path(__file__).resolve().parent / "ch07_jinja_macros"
os.chdir(HERE)
os.environ["DBT_PROFILES_DIR"] = str(HERE)
os.environ["DBT_SEND_ANONYMOUS_USAGE_STATS"] = "false"
os.environ["DBT_RAW_DB"] = "raw_dev"
DB = HERE / "ch07.duckdb"

for p in (DB, HERE / "target", HERE / "logs"):
    if p.is_dir():
        shutil.rmtree(p)
    elif p.exists():
        p.unlink()

dbt = dbtRunner()


def run(*args):
    res = dbt.invoke(list(args) + ["--quiet", "--log-level", "none"])
    if res.exception:
        raise res.exception
    return res


def sql(query, show=True):
    con = duckdb.connect(str(DB))
    rows = con.execute(query).fetchall()
    con.close()
    if show:
        for row in rows:
            print(*row, sep=" | ")
    return rows


def statuses(title, res):
    print(f"-- {title}")
    for name, status in sorted((r.node.name, str(r.status)) for r in res.result.results):
        print(f"{name}: {status}")


def analysis(name):
    return next((HERE / "target" / "compiled").rglob(f"analyses/{name}.sql")).read_text()


# Сырые данные: в проекте их грузит внешний процесс, у нас это обычный SQL.
sql("""
    create schema raw;
    create table raw.events as
    select * from (values
        (1, 10, date '2024-03-01'), (2, 20, date '2024-03-02'),
        (3, 30, date '2024-03-03'), (4, 40, date '2024-03-04'),
        (5, 50, date '2024-03-05')
    ) t(event_id, amount, updated_at)
""", show=False)

statuses("dbt run --target dev", run("run", "--target", "dev"))
run("compile", "--target", "dev")

print("-- выражения, переменные, if, for, фильтры (скомпилированный результат)")
for name in ("expressions", "var_set", "var_reassign", "var_block", "if_example", "for_example", "filters"):
    print(f"[{name}]")
    print("\n".join(line for line in analysis(name).splitlines() if line.strip()))
print("-- пробелы: repr результата")
print("до: ", repr(analysis("ws_before")))
print("после:", repr(analysis("ws_after")))

print("-- функции dbt (target dev)")
print(analysis("introspection").strip())

print("-- phone_number_formatter")
sql("select CustomerName, PhoneNumber from dev_anna.stg_crm_customers order by CustomerId")

print("-- цикл for и макрос get_order_statuses")
compiled = next((HERE / "target" / "compiled").rglob("models/marts/daily_orders.sql")).read_text()
print("\n".join(line for line in compiled.splitlines() if line.strip()))
sql("select * from dev_anna.daily_orders order by 1")
for a, b in (("daily_orders_plain", "daily_orders_loop"), ("daily_orders_plain", "daily_orders")):
    n = sql(f"select count(*) from (select * from dev_anna.{a} except select * from dev_anna.{b})", show=False)[0][0]
    print(f"{a} против {b}: строк-различий {n}")

# --- var и backfill ---------------------------------------------------------
print("-- events_inc: первая сборка")
sql("select * from dev_anna.events_inc order by 1")
# В источнике: старые строки 3 и 4 исправили задним числом, и пришли два новых события.
sql("""
    update raw.events set amount = amount + 5 where event_id in (3, 4);
    insert into raw.events values (6, 60, date '2024-03-06'), (7, 70, date '2024-03-07')
""", show=False)
run("run", "--target", "dev", "--select", "events_inc")
print("-- обычный запуск: исправления старых строк 3 и 4 не видны")
sql("select * from dev_anna.events_inc order by 1")
run("run", "--target", "dev", "--select", "events_inc", "--vars", '{"backfill_date": "2024-03-03"}')
print("-- запуск с backfill_date=2024-03-03: строки 3 и 4 обновлены")
sql("select * from dev_anna.events_inc order by 1")
compiled = next((HERE / "target" / "compiled").rglob("models/marts/events_inc.sql")).read_text()
print("-- скомпилированный SQL последнего запуска")
print("\n".join(line for line in compiled.splitlines() if line.strip()))

# --- схемы и target ---------------------------------------------------------
tables = ("select table_schema, table_name, table_type from information_schema.tables "
          "where table_catalog = 'ch07' and table_schema <> 'raw' order by 1, 2")
print("-- схемы в dev (макрос generate_schema_name)")
sql(tables)
print("-- имена схем в dev")
print(analysis("schema_names").strip())
statuses("dbt run --target prod", run("run", "--target", "prod"))
run("compile", "--target", "prod")
print("-- имена схем в prod")
print(analysis("schema_names").strip())
print("-- схемы после запуска в prod")
sql(tables.replace("order by 1, 2", "and table_schema not like 'dev_anna%' order by 1, 2"))
