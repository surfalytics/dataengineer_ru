"""Глава 8: hooks на DuckDB. Печатает только стабильные строки."""
import os
import shutil
from pathlib import Path

import duckdb
from dbt.cli.main import dbtRunner

HERE = Path(__file__).resolve().parent / "ch08_hooks"
os.chdir(HERE)
os.environ["DBT_PROFILES_DIR"] = str(HERE)
os.environ["DBT_SEND_ANONYMOUS_USAGE_STATS"] = "false"

for p in (HERE / "ch08.duckdb", HERE / "target", HERE / "logs"):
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
    for r in res.result.results:
        if r.node.resource_type.value == "model":  # хуки dbt тоже кладёт в результаты
            print(f"{r.node.name}: {r.status}")


def query(sql):
    con = duckdb.connect(str(HERE / "ch08.duckdb"))
    try:
        return con.execute(sql).fetchall()
    finally:
        con.close()


def trace():
    for n, label in query("select n, label from hook_trace order by n"):
        print(f"{n}. {label}")


show("dbt run (target dev)", run("run", "--exclude", "tag:fails"))
print("-- порядок хуков")
trace()
print("-- таблица dbt_logs в dev:",
      query("select count(*) from information_schema.tables where table_name = 'dbt_logs'")[0][0], "шт.")
print("-- параметр сессии из pre-hook:", query("select time_zone from hr_session")[0][0])
print("-- комментарии к колонкам из post-hook")
for row in query("""select column_name, comment from duckdb_columns()
                    where table_name = 'dim_employees' and comment is not null order by column_name"""):
    print(row)

show("dbt run (target prod)", run("run", "--exclude", "tag:fails", "--target", "prod"))
show("dbt run --select tag:fails (target prod)", run("run", "--select", "tag:fails", "--target", "prod"))
print("-- порядок хуков при падении модели")
trace()
print("-- dbt_logs")
for row in query("""select node_unique_id, result_status, started_at is not null as has_time
                    from dbt_logs order by result_status, node_unique_id"""):
    print(row)
print("-- запусков в dbt_logs:", query("select count(distinct invocation_id) from dbt_logs")[0][0])

before = query("select (select count(*) from dbt_logs), (select count(*) from hook_trace)")[0]
run("run-operation", "clone_to_dev", "--args", "{table_name: dim_employees}", "--target", "prod")
after = query("select (select count(*) from dbt_logs), (select count(*) from hook_trace)")[0]
print("-- run-operation: строк в dev_dim_employees:", query("select count(*) from dev_dim_employees")[0][0])
print("-- run-operation не запускает on-run хуки:", before == after)
