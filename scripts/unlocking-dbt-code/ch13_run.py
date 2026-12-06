"""Глава 13: semantic layer на DuckDB. dbt собирает модели, MetricFlow (команда mf) считает метрики.
Печатает только стабильные строки."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent / "ch13_semantic_layer"
MF = Path(sys.executable).parent / "mf"
os.chdir(HERE)
os.environ["DBT_PROFILES_DIR"] = str(HERE)
os.environ["DBT_SEND_ANONYMOUS_USAGE_STATS"] = "false"

for p in (HERE / "ch13.duckdb", HERE / "target", HERE / "logs"):
    if p.is_dir():
        shutil.rmtree(p)
    elif p.exists():
        p.unlink()

# dbt-duckdb держит файл базы открытым, пока живёт процесс. Поэтому dbt идёт в отдельном
# процессе: после него mf и duckdb спокойно читают файл.
DBT_RUN = """
from dbt.cli.main import dbtRunner
res = dbtRunner().invoke(["run", "--quiet", "--log-level", "none"])
if res.exception:
    raise res.exception
for r in sorted(res.result.results, key=lambda r: r.node.name):
    print(f"{r.node.name}: {r.status}")
"""
print("-- dbt run")
subprocess.run([sys.executable, "-I", "-c", DBT_RUN], check=True)


def mf(*args):
    p = subprocess.run([str(MF), *args], capture_output=True, text=True)
    out = p.stdout + p.stderr
    return out.replace("\r", "\n").split("\n")


def query(title, *args):
    lines = mf("query", *args)
    if not any("Success" in line for line in lines):
        raise RuntimeError("\n".join(lines[-15:]))
    i = max(k for k, line in enumerate(lines) if "Success" in line)
    print(f"-- {title}")
    print("\n".join(line.rstrip() for line in lines[i + 1:] if line.strip()))


manifest = json.loads((HERE / "target" / "semantic_manifest.json").read_text())
print("-- метрики из semantic_manifest.json")
for m in sorted(manifest["metrics"], key=lambda m: m["name"]):
    print(f"{m['name']}: {m['type']}")

print("-- mf list dimensions --metrics number_of_orders")
for line in mf("list", "dimensions", "--metrics", "number_of_orders"):
    if line.startswith("•"):
        print(line)

query("число заказов и чистая сумма по статусам",
      "--metrics", "number_of_orders,net_order_value",
      "--group-by", "order__order_status", "--order", "order__order_status")

con = duckdb.connect(str(HERE / "ch13.duckdb"))
print("-- то же руками на SQL")
for row in con.execute("""
    select order_status, count(*), sum(gross_value - discount_value)
    from fct_orders group by 1 order by 1""").fetchall():
    print(row)
con.close()

query("завершённые заказы по странам (метрика с filter и join)",
      "--metrics", "completed_orders",
      "--group-by", "customer__country", "--order", "customer__country")

query("доля отмен по месяцам (ratio)",
      "--metrics", "order_cancellation_rate,number_of_orders",
      "--group-by", "metric_time__month", "--order", "metric_time__month")

query("заказы с начала года (cumulative)",
      "--metrics", "year_to_date_orders",
      "--group-by", "metric_time__day",
      "--where", "{{ TimeDimension('metric_time','day') }} in ('2024-01-05','2024-02-11','2024-02-28')",
      "--order", "metric_time__day")

query("остаток на счетах по месяцам (non_additive_dimension)",
      "--metrics", "account_balance",
      "--group-by", "metric_time__month", "--order", "metric_time__month")
query("остаток на счетах за квартал: значение на последний день",
      "--metrics", "account_balance", "--group-by", "metric_time__quarter")

con = duckdb.connect(str(HERE / "ch13.duckdb"))
print("-- остаток за квартал, если просто сложить (так делать нельзя)")
print(con.execute("select sum(balance) from fct_account_balances").fetchone())
con.close()

print("-- mf query --explain: SQL, который построил MetricFlow")
lines = mf("query", "--metrics", "number_of_orders", "--group-by", "customer__country", "--explain")
i = max(k for k, line in enumerate(lines) if line.startswith("SELECT"))
print("\n".join(line.rstrip() for line in lines[i:] if line.strip()))

print("-- метрика с недоступным измерением")
text = "\n".join(mf("query", "--metrics", "account_balance", "--group-by", "order__order_status"))
if "does not match any of the available group-by-items" in text:
    print("ERROR: account_balance не знает измерение order__order_status (нет пути join)")

print("-- mf validate-configs")
for line in mf("validate-configs"):
    if "ERRORS:" in line:
        print(re.sub(r".*?(Successfully validated [^(]*)\((ERRORS: \d+).*", r"\1\2", line).strip())
