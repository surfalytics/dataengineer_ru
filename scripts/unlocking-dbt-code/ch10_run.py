"""Глава 10: документация dbt на DuckDB. Печатает только стабильные строки."""
import json
import os
import shutil
from pathlib import Path

import duckdb
from dbt.cli.main import dbtRunner

HERE = Path(__file__).resolve().parent / "ch10_documentation"
os.chdir(HERE)
os.environ["DBT_PROFILES_DIR"] = str(HERE)
os.environ["DBT_SEND_ANONYMOUS_USAGE_STATS"] = "false"

for p in (HERE / "ch10.duckdb", HERE / "target", HERE / "logs"):
    if p.is_dir():
        shutil.rmtree(p)
    elif p.exists():
        p.unlink()

# Сырые данные: в книге их грузит внешний процесс, у нас это обычный SQL.
con = duckdb.connect(str(HERE / "ch10.duckdb"))
con.execute("create schema raw")
con.execute("""
    create table raw.orders as
    select * from (values
        (1, 'Кофе', 8.0, 'completed', timestamp '2026-01-05 10:00:00'),
        (2, 'Кофе', 8.0, 'completed', timestamp '2026-01-05 11:30:00'),
        (3, 'Чай', 5.0, 'refunded', timestamp '2026-01-05 12:00:00'),
        (4, 'Кружка', 12.0, 'completed', timestamp '2026-01-06 09:00:00'),
        (5, 'Чай', 5.0, 'cancelled', timestamp '2026-01-06 10:00:00')
    ) t(order_id, product, amount, status, ordered_at)
""")
con.close()

dbt = dbtRunner()


def run(*args):
    res = dbt.invoke(list(args) + ["--quiet", "--log-level", "none"])
    if res.exception:
        raise res.exception
    return res


print("-- dbt run")
for r in sorted(run("run").result.results, key=lambda r: r.node.name):
    print(f"{r.node.name}: {r.status}")

run("docs", "generate")
target = HERE / "target"
print("-- dbt docs generate: файлы в target/")
for name in ("manifest.json", "catalog.json", "index.html", "assets/company_logo.png"):
    print(f"{name}: {'есть' if (target / name).exists() else 'нет'}")

manifest = json.loads((target / "manifest.json").read_text())
catalog = json.loads((target / "catalog.json").read_text())
PREFIX = "model.ch10_documentation."

sales = manifest["nodes"][PREFIX + "sales"]
print("-- sales: описание модели")
print(sales["description"].strip())
print("-- sales: описания колонок (после подстановки doc block)")
for col, c in sales["columns"].items():
    print(f"{col}: {c['description']}")
print("-- sales: meta (конфиг в SQL переопределил contact)")
print(sales["config"]["meta"])

src = manifest["sources"]["source.ch10_documentation.product_db.orders"]
print("-- source orders: meta берётся с уровня source")
print(src["source_meta"])
print("-- source orders: колонка status (doc block order_status)")
print(src["columns"]["status"]["description"].strip().splitlines()[0])

print("-- doc blocks проекта")
for key in sorted(k for k in manifest["docs"] if k.startswith("doc.ch10_documentation.")):
    print(key)

# Каталог: типы колонок, которые dbt читает из хранилища.
print("-- catalog.json: колонки stg_orders")
for name, c in catalog["nodes"][PREFIX + "stg_orders"]["columns"].items():
    print(f"{name}: {c['type']}")

# Покрытие: сколько колонок каждой модели имеют описание.
print("-- покрытие описаниями (колонки моделей)")
for uid in sorted(catalog["nodes"]):
    node = manifest["nodes"][uid]
    cols = catalog["nodes"][uid]["columns"]
    documented = [
        c for c in cols
        if node["columns"].get(c, {}).get("description", "").strip()
    ]
    print(f"{node['name']}: {len(documented)} из {len(cols)}")
