"""Глава 5: запуск DAG ch05_segments_dag.py без сервера через dag.test() для двух дат, повтор первой даты.
Нужен Airflow 3.4.0 (команда airflow рядом с python) и duckdb. Всё во временной папке."""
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
work = home / "work"
dags = home / "dags"
work.mkdir()
dags.mkdir()
shutil.copy(folder / "ch05_segments_dag.py", dags / "ch05_segments_dag.py")
env = dict(os.environ, AIRFLOW_HOME=str(home), AIRFLOW__CORE__DAGS_FOLDER=str(dags),
           AIRFLOW__CORE__LOAD_EXAMPLES="False", CH05_WORK=str(work))
os.environ.update(env)
logging.disable(logging.CRITICAL)
airflow = str(Path(sys.executable).parent / "airflow")
for args in (("db", "migrate"), ("dags", "reserialize")):
    subprocess.run([airflow, *args], env=env, capture_output=True)

# silver-таблицы: 200 пользователей (у каждого десятого плохой email), просмотры считаем по формуле
con = duckdb.connect(str(work / "lake.duckdb"))
con.execute("""
CREATE TABLE silver_users AS
SELECT i AS id, 'user' || i || '@example.com' AS email, 'User ' || i AS full_name, i % 10 <> 0 AS valid_email
FROM range(1, 201) t(i)""")
con.execute("""
CREATE TABLE silver_pageviews_by_items AS
SELECT u.id AS user_id, 'item' || (v % 5) AS page,
       CAST(DATE '2025-01-10' - CAST((v + u.id) % 12 AS INTEGER) AS TIMESTAMP) AS received_at
FROM silver_users u, range(1, 61) t(v)
WHERE v <= (u.id * 7) % 60""")
con.close()

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    from airflow.dag_processing.dagbag import DagBag

    bag = DagBag(dag_folder=str(dags))
print("ошибки импорта:", bag.import_errors or "нет")
dag = bag.dags["ch05_user_engagement_segments"]


def run(date):
    when = datetime.fromisoformat(date).replace(tzinfo=timezone.utc)
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        dr = dag.test(logical_date=when)
    states = {ti.task_id: str(ti.state) for ti in dr.get_task_instances()}
    con = duckdb.connect(str(work / "lake.duckdb"), read_only=True)
    seg = con.execute("SELECT engagement_segment, COUNT(*) FROM gold_user_engagement_segments "
                      "GROUP BY 1 ORDER BY 1").fetchall()
    con.close()
    print(f"запуск {date}:")
    for t in ("segment_users", "export_to_csv", "upload_to_bucket", "notify_success"):
        print(f"  {t}: {states[t]}")
    print("  сегменты:", ", ".join(f"{s}={n}" for s, n in seg))


run("2025-01-10")
run("2025-01-15")
run("2025-01-10")  # повтор первой даты: таблица пересобирается, результат тот же
print("файлы в bucket:", *sorted(p.name for p in (work / "bucket" / "customer-segments").iterdir()))
print("письма:", *sorted(p.name for p in (work / "mailbox").iterdir()))
print("строк в CSV за 2025-01-10:",
      sum(1 for _ in open(work / "bucket" / "customer-segments" / "segmented_users_2025-01-10.csv")) - 1)
shutil.rmtree(home, ignore_errors=True)
