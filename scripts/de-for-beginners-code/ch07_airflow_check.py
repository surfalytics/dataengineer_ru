"""Глава 7: запуск DAG customer_etl без сервера через dag.test(), статусы задач и проверка цикла.
Нужен Airflow 3.4.0 (команда airflow рядом с python). БД Airflow: sqlite во временной папке."""
import contextlib
import io
import logging
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import duckdb

folder = Path(__file__).resolve().parent
home = Path(tempfile.mkdtemp())
dags = home / "dags"
dags.mkdir()
for name in ("ch07_customer_dag.py", "ch07_batch_etl.py"):
    shutil.copy(folder / name, dags / name)
env = dict(os.environ, AIRFLOW_HOME=str(home), AIRFLOW__CORE__DAGS_FOLDER=str(dags),
           AIRFLOW__CORE__LOAD_EXAMPLES="False")
os.environ.update(env)
sys.path.insert(0, str(dags))
logging.disable(logging.CRITICAL)
airflow = str(Path(sys.executable).parent / "airflow")
for args in (("db", "migrate"), ("dags", "reserialize")):
    subprocess.run([airflow, *args], env=env, capture_output=True)

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    from airflow.dag_processing.dagbag import DagBag

    bag = DagBag(dag_folder=str(dags))
print("ошибки импорта:", bag.import_errors or "нет")
dag = bag.dags["customer_etl"]
for t in dag.tasks:
    print(f"{t.task_id}: после него идёт {sorted(t.downstream_task_ids) or 'ничего'}")


def run():
    when = datetime(2025, 5, 1, tzinfo=timezone.utc)
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        dr = dag.test(logical_date=when)
    return {ti.task_id: str(ti.state) for ti in dr.get_task_instances()}


def table_size():
    con = duckdb.connect(str(home / "bakery.duckdb"), read_only=True)
    try:
        return con.execute("SELECT count(*) FROM customers").fetchone()[0]
    finally:
        con.close()


for n in (1, 2):
    states = run()
    print(f"запуск {n}:", {k: states[k] for k in sorted(states)})
    print(f"  строк в customers: {table_size()}")

# цикл в графе: Airflow его не принимает
from airflow.sdk import DAG  # noqa: E402
from airflow.providers.standard.operators.empty import EmptyOperator  # noqa: E402

try:
    with DAG(dag_id="cycle_demo", schedule=None, start_date=datetime(2025, 1, 1, tzinfo=timezone.utc)) as bad:
        a, b = EmptyOperator(task_id="a"), EmptyOperator(task_id="b")
        a >> b >> a
    bad.check_cycle()
    print("цикл принят")
except Exception as exc:  # noqa: BLE001
    print("цикл отклонён:", type(exc).__name__)
shutil.rmtree(home, ignore_errors=True)
