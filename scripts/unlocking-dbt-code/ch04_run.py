"""Глава 4: sources и seeds на DuckDB. Печатает только стабильные строки."""
import os
import shutil
from pathlib import Path

import duckdb
from dbt.cli.main import dbtRunner

HERE = Path(__file__).resolve().parent / "ch04_sources_seeds"
os.chdir(HERE)
os.environ["DBT_PROFILES_DIR"] = str(HERE)
os.environ["DBT_SEND_ANONYMOUS_USAGE_STATS"] = "false"

for p in (HERE / "ch04.duckdb", HERE / "target", HERE / "logs", HERE / "state"):
    if p.is_dir():
        shutil.rmtree(p)
    elif p.exists():
        p.unlink()

# Сырые данные: их в книге грузит внешний процесс, у нас это обычный SQL.
con = duckdb.connect(str(HERE / "ch04.duckdb"))
con.execute("create schema product")
con.execute("""
    create table product.items as
    select * from (values
        (1, 'Кофе', 8.0, now()::timestamp - interval 30 hour),
        (2, 'Чай',  5.0, now()::timestamp - interval 30 hour),
        (3, 'Кружка', 12.0, now()::timestamp - interval 30 hour)
    ) t(id, name, price, loaded_at)
""")
con.execute("""
    create table product.purchases as
    select * from (values
        (1, 1, 'CA', now()::timestamp - interval 2 hour),
        (2, 1, 'NY', now()::timestamp - interval 2 hour),
        (3, 2, 'CA', now()::timestamp - interval 2 hour),
        (4, 3, 'TX', now()::timestamp - interval 2 hour),
        (5, 3, 'ZZ', now()::timestamp - interval 2 hour)
    ) t(id, item_id, state_code, loaded_at)
""")
con.execute("""
    create table product.item_types as
    select 1 as item_id, 'напиток' as kind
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
    for r in res.result.results:
        name = getattr(r.node, "name", None) or r.node.unique_id
        print(f"{name}: {r.status}")


show("dbt seed", run("seed"))
show("dbt run", run("run"))
show("dbt test --select source:product", run("test", "--select", "source:product"))
show("dbt source freshness", run("source", "freshness"))

compiled = next((HERE / "target" / "compiled").rglob("purchases_by_state.sql"))
print("-- скомпилированная модель")
print(compiled.read_text().strip())

con = duckdb.connect(str(HERE / "ch04.duckdb"))
print("-- purchases_by_state")
for row in con.execute("select * from purchases_by_state order by state_name").fetchall():
    print((row[0], row[1], float(row[2])))
con.close()

# source_status:fresher+: нужен снимок прошлой проверки (sources.json).
state = HERE / "state"
state.mkdir()
shutil.copy(HERE / "target" / "sources.json", state / "sources.json")
run("source", "freshness")
nothing = run("ls", "--select", "source_status:fresher+", "--state", str(state), "--resource-type", "model")
print("-- данные не менялись: source_status:fresher+ выбирает", nothing.result or "ничего")

con = duckdb.connect(str(HERE / "ch04.duckdb"))
con.execute("insert into product.purchases values (6, 2, 'WA', now()::timestamp)")
con.close()
run("source", "freshness")
fresh = run("ls", "--select", "source_status:fresher+", "--state", str(state), "--resource-type", "model")
print("-- пришла новая покупка: source_status:fresher+ выбирает", fresh.result)
