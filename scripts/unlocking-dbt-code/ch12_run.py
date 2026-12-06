"""Глава 12: groups, access, contracts и model versions на DuckDB. Печатает только стабильные строки."""
import os
import shutil
from pathlib import Path

import duckdb
from dbt.cli.main import dbtRunner

HERE = Path(__file__).resolve().parent / "ch12_mesh"
os.chdir(HERE)
os.environ["DBT_PROFILES_DIR"] = str(HERE)
os.environ["DBT_SEND_ANONYMOUS_USAGE_STATS"] = "false"

for p in (HERE / "ch12.duckdb", HERE / "target", HERE / "logs"):
    if p.is_dir():
        shutil.rmtree(p)
    elif p.exists():
        p.unlink()


def raw(rows):
    con = duckdb.connect(str(HERE / "ch12.duckdb"))
    con.execute("create schema if not exists raw")
    con.execute("drop table if exists raw.sales_orders")
    con.execute("""
        create table raw.sales_orders as
        select * from (values %s) t(order_id, customer_id, order_date, amount, channel, order_status)
    """ % rows)
    con.close()


GOOD = """
    (1, 10, date '2026-01-01', 20.0, 'web', 'paid'),
    (2, 11, date '2026-01-01', 35.5, 'app', 'paid'),
    (3, 10, date '2026-01-02', 12.0, 'web', 'paid')
"""
raw(GOOD)

dbt = dbtRunner()


def run(*args):
    return dbt.invoke(list(args) + ["--quiet", "--log-level", "none"])


def label(node):
    v = getattr(node, "version", None)
    return f"{node.name}.v{v}" if v else node.name


def table_lines(msg):
    """Из длинного сообщения dbt берём только таблицу несовпадений."""
    rows = [l.strip() for l in msg.splitlines() if l.strip().startswith("|")]
    return [r for i, r in enumerate(rows) if i != 1]


def show(title, res):
    print(f"-- {title}")
    if res.exception:
        print("ошибка:", str(res.exception).strip().splitlines()[0])
        return
    for r in res.result.results:
        print(f"{label(r.node)}: {r.status}")


show("dbt build", run("build"))

con = duckdb.connect(str(HERE / "ch12.duckdb"))
print("-- orders v1 и v2: колонки")
for v in ("orders_v1", "orders_v2"):
    cols = [r[0] for r in con.execute(f"describe {v}").fetchall()]
    print(v, cols)
print("-- orders_v2")
for row in con.execute("select order_id, purchased_at, source_channel from orders_v2 order by 1").fetchall():
    print(row)
print("-- revenue_summary")
print(con.execute("select total_revenue, days from revenue_summary").fetchall())
print("-- channel_report (ref('orders') берёт latest_version = v2)")
print(con.execute("select * from channel_report order by 1").fetchall())
con.close()

# Нарушение access: marketing хочет private-модель finance.
bad = HERE / "models" / "marketing" / "peek.sql"
bad.write_text("select * from {{ ref('revenue_by_day') }}\n")
res = run("parse")
print("-- ref на private-модель другой группы")
print("ошибка:", str(res.exception).strip().splitlines()[1].strip() if res.exception else "нет")
bad.unlink()

# Нарушение contract: в SQL появилась лишняя колонка.
v1 = HERE / "models" / "sales" / "orders_v1.sql"
orig = v1.read_text()
v1.write_text(orig.replace("order_date::date as order_date", "order_date::date as order_date,\n    order_status"))
res = run("run", "--select", "orders.v1")
print("-- contract: лишняя колонка order_status")
for r in res.result.results:
    print(f"{label(r.node)}: {r.status}")
    print("\n".join(table_lines(r.message)))
v1.write_text(orig)

# Нарушение contract: изменился тип.
v1.write_text(orig.replace("order_id::integer as order_id", "order_id::varchar as order_id"))
res = run("run", "--select", "orders.v1")
print("-- contract: order_id стал строкой")
for r in res.result.results:
    print(f"{label(r.node)}: {r.status}")
    print("\n".join(table_lines(r.message)))
v1.write_text(orig)

# Constraint: дубль order_id нарушает primary key.
raw(GOOD.rstrip() + ",\n    (3, 12, date '2026-01-03', 5.0, 'web', 'paid')")
res = run("run", "--select", "orders.v1")
print("-- constraint: дубль order_id")
for r in res.result.results:
    print(f"{label(r.node)}: {r.status}")
    print(r.message.strip().splitlines()[1].strip())
