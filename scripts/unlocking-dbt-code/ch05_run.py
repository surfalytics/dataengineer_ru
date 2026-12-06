"""Глава 5: модели dbt на DuckDB. Печатает только стабильные строки."""
import json
import os
import shutil
from pathlib import Path

import duckdb
from dbt.cli.main import dbtRunner

HERE = Path(__file__).resolve().parent / "ch05_models"
os.chdir(HERE)
os.environ["DBT_PROFILES_DIR"] = str(HERE)
os.environ["DBT_SEND_ANONYMOUS_USAGE_STATS"] = "false"

for p in (HERE / "ch05.duckdb", HERE / "target", HERE / "logs"):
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


def show(title, res):
    print(f"-- {title}")
    for r in sorted(res.result.results, key=lambda r: r.node.name):
        print(f"{r.node.name}: {r.status}")


def query(sql):
    con = duckdb.connect(str(HERE / "ch05.duckdb"))
    rows = con.execute(sql).fetchall()
    con.close()
    return rows


def ls(title, *selection):
    res = run("ls", "--resource-type", "model", "--output", "name", *selection)
    print(f"{title}: {', '.join(sorted(res.result))}")


def find(kind, name):
    return next((HERE / "target" / kind).rglob(name))


show("dbt seed", run("seed"))
show("dbt run", run("run"))

print("-- stg_orders: скомпилированный SQL (view)")
print(find("compiled", "stg_orders.sql").read_text().strip())
print("-- stg_orders: SQL, который dbt отправил в базу")
print(find("run", "stg_orders.sql").read_text().strip())

print("-- ephemeral: скомпилированная модель fct_open_orders_by_person")
print(find("compiled", "fct_open_orders_by_person.sql").read_text().strip())
print("-- объекты в базе (ephemeral-модели среди них нет)")
for name, kind in query("select table_name, table_type from information_schema.tables "
                        "where table_name like 'int_%' order by 1"):
    print(name, kind)

print("-- Python-модель product_closeout")
for row in query("select * from product_closeout order by product_id"):
    print(row[:4] + (float(row[4]),))

print("-- materialization каждой модели (итог после всех уровней конфигурации)")
manifest = json.loads((HERE / "target" / "manifest.json").read_text())
for node in sorted(manifest["nodes"].values(), key=lambda n: n["name"]):
    if node["resource_type"] == "model":
        print(f"{node['name']}: {node['config']['materialized']}")

# Новые данные: заказ 1 обновили, пришёл заказ 4.
print("-- fct_revenue_orders после первого запуска")
for row in query("select order_id, order_status, revenue from fct_revenue_orders order by 1"):
    print(row)
con = duckdb.connect(str(HERE / "ch05.duckdb"))
con.execute("update raw_orders set order_status = 'shipped', updated_at = timestamp '2025-01-05 09:00:00' where order_id = 1")
con.execute("insert into raw_orders values (4, 11, 'boris lee', '2025-01-05 11:00:00', 'placed', '2025-01-05 11:00:00')")
con.execute("insert into raw_orderitems values (7, 4, 1)")
con.close()
run("run")
for model in ("fct_revenue_orders", "fct_revenue_orders_delete_insert", "fct_revenue_orders_append"):
    print(f"-- {model} после второго запуска")
    for row in query(f"select order_id, order_status, revenue from {model} order by order_id, updated_at"):
        print(row)

run("run", "--select", "fct_revenue_orders_append", "--full-refresh")
print("-- fct_revenue_orders_append после --full-refresh:", query("select count(*) from fct_revenue_orders_append")[0][0], "строки")

print("-- node selection")
ls("fct_revenue_orders", "--select", "fct_revenue_orders")
ls("+fct_revenue_orders", "--select", "+fct_revenue_orders")
ls("int_orders_items_products_joined+", "--select", "int_orders_items_products_joined+")
ls("1+fct_revenue_orders", "--select", "1+fct_revenue_orders")
ls("dim_products fct_open_orders_by_person", "--select", "dim_products", "fct_open_orders_by_person")
ls("+fct_revenue_orders,+fct_open_orders_by_person", "--select", "+fct_revenue_orders,+fct_open_orders_by_person")
ls("tag:finance", "--select", "tag:finance")
ls("config.materialized:incremental", "--select", "config.materialized:incremental")
ls("marts.product.*", "--select", "marts.product.*")
ls("path:models/marts --exclude tag:finance", "--select", "path:models/marts", "--exclude", "tag:finance")
ls("--selector incremental_finance", "--selector", "incremental_finance")
