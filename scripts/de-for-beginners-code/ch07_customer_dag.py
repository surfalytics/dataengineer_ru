"""Глава 7: DAG customer_etl. Три задачи: extract -> transform -> load. Airflow 3.4."""
import os
from datetime import timedelta
from pathlib import Path

import duckdb
import pandas as pd
import pendulum
from airflow.sdk import dag, task

from ch07_batch_etl import extract, load, transform

HOME = Path(os.environ.get("AIRFLOW_HOME", "."))


@dag(
    dag_id="customer_etl",
    schedule="@daily",
    start_date=pendulum.datetime(2025, 1, 1, tz="UTC"),
    catchup=False,
    default_args={"retries": 1, "retry_delay": timedelta(minutes=5)},
)
def customer_etl():
    @task
    def extract_task() -> str:
        staging = HOME / "staging"  # staging area: сюда падают сырые данные
        staging.mkdir(exist_ok=True)
        path = staging / "customers_raw.csv"
        extract().to_csv(path, index=False)
        return str(path)

    @task
    def transform_task(raw_path: str) -> str:
        clean_path = Path(raw_path).with_name("customers_clean.csv")
        transform(pd.read_csv(raw_path)).to_csv(clean_path, index=False)
        return str(clean_path)

    @task
    def load_task(clean_path: str) -> int:
        con = duckdb.connect(str(HOME / "bakery.duckdb"))
        return load(pd.read_csv(clean_path), con)

    load_task(transform_task(extract_task()))


customer_etl()
