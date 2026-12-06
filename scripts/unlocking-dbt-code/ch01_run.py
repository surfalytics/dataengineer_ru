"""Глава 1: знакомство с dbt на DuckDB. Печатает только стабильные строки."""
import os
import shutil
from pathlib import Path

import duckdb
import yaml
from dbt.cli.main import dbtRunner

HERE = Path(__file__).resolve().parent / "ch01_intro_dbt"
os.chdir(HERE)
os.environ["DBT_PROFILES_DIR"] = str(HERE)
os.environ["DBT_SEND_ANONYMOUS_USAGE_STATS"] = "false"

for p in (HERE / "ch01.duckdb", HERE / "target", HERE / "logs"):
    if p.is_dir():
        shutil.rmtree(p)
    elif p.exists():
        p.unlink()

# Сырые данные: в проде их грузит внешний инструмент (ELT), у нас это обычный SQL.
con = duckdb.connect(str(HERE / "ch01.duckdb"))
con.execute("create schema raw")
con.execute("""
    create table raw.orders as
    select * from (values
        (1, 'Анна',  'de', '12.50', '2025-01-03'),
        (2, 'Борис', 'fr', '40.00', '2025-01-03'),
        (3, 'Анна',  'de', '25.00', '2025-01-04'),
        (4, 'Вера',  'pl', '60.00', '2025-01-05')
    ) t(order_id, customer, country_code, amount, created_at)
""")
con.close()

dbt = dbtRunner()


def run(*args):
    return dbt.invoke(list(args) + ["--quiet", "--log-level", "none"])


def show(title, res):
    print(f"-- {title}")
    for r in res.result.results:
        name = getattr(r.node, "name", None) or r.node.unique_id
        print(f"{r.node.resource_type}: {name}: {r.status}")


def query(sql):
    con = duckdb.connect(str(HERE / "ch01.duckdb"))
    rows = con.execute(sql).fetchall()
    con.close()
    return rows


show("dbt build", run("build"))

print("-- объекты в базе (ephemeral-модели среди них нет)")
for row in query("""select table_name, table_type from information_schema.tables
                    where table_schema = 'main' order by table_name"""):
    print(row)

print("-- orders_by_country")
for row in query("select country_name, big_orders, revenue from orders_by_country order by 1"):
    print((row[0], row[1], float(row[2])))

compiled = HERE / "target" / "compiled" / "ch01_intro_dbt" / "models"
print("-- compiled: SQL без Jinja, только SELECT")
print((compiled / "staging" / "stg_orders.sql").read_text().strip().split("\n", 1)[1].strip())
print("-- compiled: ephemeral встроен как CTE")
print((compiled / "marts" / "orders_by_country.sql").read_text().strip())
print("-- run: то, что уходит в базу, уже с DDL")
sent = (HERE / "target" / "run" / "ch01_intro_dbt" / "models" / "staging" / "stg_orders.sql").read_text()
print("\n".join(l for l in sent.strip().split("\n") if l.strip().startswith("create")))

print("-- incremental: orders_log")
print("после первого запуска:", query("select count(*) from orders_log")[0][0], "строки")
con = duckdb.connect(str(HERE / "ch01.duckdb"))
con.execute("insert into raw.orders values (5, 'Глеб', 'fr', '30.00', '2025-01-06')")
con.close()
run("run", "--select", "stg_orders", "orders_log")
print("после нового заказа:", query("select count(*) from orders_log")[0][0], "строк")
run("run", "--select", "orders_log", "--full-refresh")
print("после --full-refresh:", query("select count(*) from orders_log")[0][0], "строк")

print("-- регистр: dbt ls --select")
for sel in ("stg_orders", "STG_ORDERS"):
    res = run("ls", "--select", sel, "--resource-type", "model")
    print(sel, "->", res.result or "ничего не нашли")
bad = run("Run")
print("команда `dbt Run` ->", type(bad.exception).__name__)

print("-- YAML: список и словарь")
print(yaml.safe_load("columns:\n  - order_id\n  - amount"))
block = yaml.safe_load("connection:\n  type: duckdb\n  path: ch01.duckdb")
flow = yaml.safe_load("connection: {type: duckdb, path: ch01.duckdb}")
print(block)
print("block == flow:", block == flow)
