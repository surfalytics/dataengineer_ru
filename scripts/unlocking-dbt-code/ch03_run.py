"""Глава 3: проект dbt с тремя target и слоями staging, intermediate, marts, masterdata.
Печатает только стабильные строки."""
import os
import shutil
import tempfile
from pathlib import Path

import duckdb
from dbt.cli.main import dbtRunner

HERE = Path(__file__).resolve().parent / "ch03_setup_project"
os.chdir(HERE)
os.environ["DBT_PROFILES_DIR"] = str(HERE)
os.environ["DBT_SEND_ANONYMOUS_USAGE_STATS"] = "false"

for p in (HERE / "ch03.duckdb", HERE / "target", HERE / "logs"):
    if p.is_dir():
        shutil.rmtree(p)
    elif p.exists():
        p.unlink()

# Сырые данные: в книге их кладёт внешний процесс, у нас это обычный SQL.
con = duckdb.connect(str(HERE / "ch03.duckdb"))
con.execute("create schema raw")
con.execute("""
    create table raw.customers as
    select * from (values
        (1, 'Анна Волк', 'ANNA@example.com', 'Берлин'),
        (2, 'Борис Лис', 'boris@example.com', 'Прага'),
        (3, 'Вера Заяц', 'Vera@example.com', 'Берлин')
    ) t(id, full_name, email, city)
""")
con.execute("""
    create table raw.orders as
    select * from (values
        (1, 'anna@example.com', 'Стол', 300.0, 'paid'),
        (2, 'anna@example.com', 'Стул', 80.0, 'paid'),
        (3, 'boris@example.com', 'Шкаф', 500.0, 'paid'),
        (4, 'vera@example.com', 'Лампа', 40.0, 'new'),
        (5, 'boris@example.com', 'Стол', 300.0, 'cancelled')
    ) t(id, customer_email, item, amount, status)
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
    for line in sorted(f"{r.node.name}: {r.status}" for r in res.result.results):
        print(line)


# 1. dbt init: каркас проекта (без вопросов про профиль)
with tempfile.TemporaryDirectory() as tmp:
    os.chdir(tmp)
    run("init", "demo_project", "--skip-profile-setup")
    root = Path(tmp) / "demo_project"
    print("-- dbt init: что создано")
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).as_posix()
        print(rel + ("/" if p.is_dir() else ""))
    os.chdir(HERE)

# 2. dbt debug: проверка конфигурации и подключения
print("-- dbt debug: успех =", run("debug").success)

# 3. dbt ls: так dbt видит папки проекта
print("-- dbt ls (модели)")
for name in sorted(run("ls", "--resource-type", "model", "--output", "name").result):
    print(name)
print("-- dbt ls --select path:models/marts")
for name in sorted(run("ls", "--select", "path:models/marts", "--resource-type", "model", "--output", "name").result):
    print(name)

# 4. dbt run на двух target: схемы разные, модели те же
show("dbt run (target dev по умолчанию)", run("run"))
show("dbt run --target prod", run("run", "--target", "prod"))

con = duckdb.connect(str(HERE / "ch03.duckdb"))
print("-- объекты в базе по схемам")
rows = con.execute("""
    select table_schema, table_name, table_type
    from information_schema.tables
    where table_schema in ('dbt_ivan', 'analytics')
    order by 1, 2
""").fetchall()
for r in rows:
    print(r)
print("-- analytics.fct_revenue")
for r in con.execute("select * from analytics.fct_revenue order by customer_id").fetchall():
    print((r[0], r[1], float(r[2])))
print("-- analytics.fct_orders_by_status")
for r in con.execute("select * from analytics.fct_orders_by_status order by status").fetchall():
    print(r)
con.close()
