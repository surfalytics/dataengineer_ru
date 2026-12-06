"""Глава 11: dbt в production на DuckDB. Среды, state:modified+, --defer, сбой в job."""
import os
import shutil
from pathlib import Path

import duckdb
from dbt.cli.main import dbtRunner

HERE = Path(__file__).resolve().parent / "ch11_production"
os.chdir(HERE)
os.environ["DBT_PROFILES_DIR"] = str(HERE)
os.environ["DBT_SEND_ANONYMOUS_USAGE_STATS"] = "false"
os.environ["PR_ID"] = "42"

for p in (HERE / "ch11.duckdb", HERE / "target", HERE / "logs", HERE / "prod_state"):
    if p.is_dir():
        shutil.rmtree(p)
    elif p.exists():
        p.unlink()

con = duckdb.connect(str(HERE / "ch11.duckdb"))
con.execute("create schema raw")
con.execute("""
    create table raw.orders as
    select * from (values
        (1, 10, 'PAID', 30.0), (2, 10, 'paid', 20.0), (3, 11, 'paid', 50.0),
        (4, 12, 'new', 15.0),  (5, 11, 'cancelled', 40.0), (6, 12, 'paid', 25.0)
    ) t(order_id, customer_id, status, amount)
""")
con.close()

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


def query(db_sql):
    c = duckdb.connect(str(HERE / "ch11.duckdb"))
    rows = c.execute(db_sql).fetchall()
    c.close()
    return rows


# 1. Production job: dbt build --target prod
show("prod: dbt build --target prod", run("build", "--target", "prod"))
print("-- схемы после prod-запуска:", [r[0] for r in query(
    "select distinct table_schema from information_schema.tables "
    "where table_schema like 'analytics' or table_schema like 'dbt_%' order by 1")])

# 2. Manifest боевого запуска: с ним CI сравнивает изменения
(HERE / "prod_state").mkdir()
shutil.copy(HERE / "target" / "manifest.json", HERE / "prod_state" / "manifest.json")

# 3. Разработчик меняет одну модель
model = HERE / "models" / "marts" / "paid_orders.sql"
original = model.read_text()
try:
    model.write_text(original.replace("amount\nfrom", "amount, status\nfrom"))
    changed = run("ls", "--target", "ci", "--select", "state:modified+",
                  "--state", str(HERE / "prod_state"), "--resource-type", "model",
                  "--output", "name")
    print("-- state:modified+ выбирает:", sorted(changed.result))

    # 4. CI-запуск: только изменённое, остальное берём из prod (--defer)
    show("ci: build --select state:modified+ --defer",
         run("build", "--target", "ci", "--select", "state:modified+",
             "--defer", "--state", str(HERE / "prod_state")))
    print("-- таблицы в схеме dbt_ci_pr_42:", [r[0] for r in query(
        "select table_name from information_schema.tables "
        "where table_schema = 'dbt_ci_pr_42' order by 1")])
    # dbt Platform сам удаляет схему PR после job; здесь делаем это руками
    c = duckdb.connect(str(HERE / "ch11.duckdb"))
    c.execute("drop schema dbt_ci_pr_42 cascade")
    c.close()
finally:
    model.write_text(original)

# 5. Сбой в production: в источник пришла строка без суммы
c = duckdb.connect(str(HERE / "ch11.duckdb"))
c.execute("insert into raw.orders values (7, 13, 'paid', null)")
c.close()
res = run("build", "--target", "prod")
show("prod после плохой строки", res)
bad = sorted(r.node.name for r in res.result.results if r.status in ("fail", "error"))
print("-- что отправить в alert:", bad, "| успех job:", res.success)
