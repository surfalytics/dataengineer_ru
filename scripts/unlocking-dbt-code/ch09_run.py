"""Глава 9: тесты dbt на DuckDB. Печатает только стабильные строки."""
import os
import re
import shutil
from pathlib import Path

import duckdb
from dbt.cli.main import dbtRunner

HERE = Path(__file__).resolve().parent / "ch09_tests"
os.chdir(HERE)
os.environ["DBT_PROFILES_DIR"] = str(HERE)
os.environ["DBT_SEND_ANONYMOUS_USAGE_STATS"] = "false"

for p in (HERE / "ch09.duckdb", HERE / "target", HERE / "logs"):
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
    rows = []
    for r in res.result.results:
        name = getattr(r.node, "name", None) or r.node.unique_id
        fails = f" (строк с ошибкой: {int(r.failures)})" if r.failures else ""
        rows.append(f"{name}: {r.status}{fails}")
    print("\n".join(sorted(rows)))


def short(name):
    """Имя теста без хвоста с хешем: так проще читать."""
    return name.split(".")[-1]


run("seed")
run("run")
show("dbt test --select test_type:generic test_type:singular", run("test", "--select", "test_type:generic", "test_type:singular", "--store-failures"))
show("dbt test --select test_type:unit", run("test", "--select", "test_type:unit"))

print("-- indirect selection для dbt ls --select stg_sales")
for mode in ("eager", "cautious"):
    out = run("ls", "--select", "stg_sales", "--resource-type", "test",
              "--indirect-selection", mode, "--exclude", "test_type:unit").result
    names = [short(n) for n in out]
    has_rel = any(n.startswith("relationships") for n in names)
    print(f"{mode}: тестов {len(names)}, есть relationships: {'да' if has_rel else 'нет'}")

con = duckdb.connect(str(HERE / "ch09.duckdb"))
audit = con.execute(
    "select table_schema, table_name from information_schema.tables "
    "where table_schema like '%dbt_test__audit' order by 2"
).fetchall()
print("-- таблицы --store-failures, в которых есть строки")
tables = {}
for schema, t in audit:
    n = con.execute(f'select count(*) from {schema}."{t}"').fetchone()[0]
    if n:
        label = re.sub(r"_[0-9a-f]{32}$", "", t)
        tables[label] = f'{schema}."{t}"'
        print(f"{label}: строк {n}")
print("-- строки теста not_negative")
for row in con.execute(f"select * from {tables['not_negative_stg_sales_price']}").fetchall():
    print(float(row[0]))
con.close()
