"""Глава 5: DAG с сегментами пользователей. Вместо Trino, MinIO и MailHog книги: DuckDB, папки и файл-письмо.
Папку для данных задаёт переменная окружения CH05_WORK."""
import csv
import os
import shutil
from pathlib import Path

import duckdb
import pendulum
from airflow.sdk import dag, task

WORK = Path(os.environ["CH05_WORK"])

SEGMENT_SQL = """
CREATE OR REPLACE TABLE gold_user_engagement_segments AS
SELECT
    u.id AS user_id,
    u.email,
    u.full_name,
    COUNT(p.page) AS total_pageviews,
    COUNT(DISTINCT DATE(p.received_at)) AS active_days,
    MAX(DATE(p.received_at)) AS last_active_date,
    DATE_DIFF('day', MAX(DATE(p.received_at)), CAST($today AS DATE)) AS days_since_last_active,
    CASE
        WHEN COUNT(p.page) >= 50 AND DATE_DIFF('day', MAX(DATE(p.received_at)), CAST($today AS DATE)) <= 3
            THEN 'high_engagement'
        WHEN COUNT(p.page) BETWEEN 10 AND 49 AND DATE_DIFF('day', MAX(DATE(p.received_at)), CAST($today AS DATE)) <= 7
            THEN 'medium_engagement'
        ELSE 'low_engagement'
    END AS engagement_segment
FROM silver_users u
LEFT JOIN silver_pageviews_by_items p ON u.id = p.user_id
WHERE u.valid_email
GROUP BY u.id, u.email, u.full_name
"""


@dag(dag_id="ch05_user_engagement_segments", schedule="@daily",
     start_date=pendulum.datetime(2025, 1, 1, tz="UTC"), catchup=False)
def user_engagement_segments():
    @task
    def segment_users(ds=None):
        # "сегодня" берём из даты запуска, а не из CURRENT_DATE: так запуск можно повторить
        con = duckdb.connect(str(WORK / "lake.duckdb"))
        con.execute(SEGMENT_SQL, {"today": ds})
        con.close()

    @task
    def export_to_csv(ds=None):
        con = duckdb.connect(str(WORK / "lake.duckdb"), read_only=True)
        cur = con.execute("SELECT * FROM gold_user_engagement_segments ORDER BY user_id")
        header = [d[0] for d in cur.description]
        rows = cur.fetchall()
        con.close()
        (WORK / "tmp").mkdir(exist_ok=True)
        name = f"segmented_users_{ds}.csv"
        with open(WORK / "tmp" / name, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(rows)
        return name  # имя файла уходит в XCom

    @task
    def upload_to_bucket(name):
        bucket = WORK / "bucket" / "customer-segments"
        bucket.mkdir(parents=True, exist_ok=True)
        shutil.copy(WORK / "tmp" / name, bucket / name)
        return name

    @task
    def notify_success(name, ds=None):
        # вместо EmailOperator и MailHog: письмо пишем в файл
        mailbox = WORK / "mailbox"
        mailbox.mkdir(exist_ok=True)
        (mailbox / f"{ds}.txt").write_text(
            f"To: marketing-team@example.com\nSubject: [Airflow] User Engagement Segments Exported\n"
            f"File: customer-segments/{name}\n")

    # цепочка: segment_users >> export_to_csv >> upload_to_bucket >> notify_success
    segmented = segment_users()
    exported = export_to_csv()
    segmented >> exported  # порядок без обмена данными задаём явно
    notify_success(upload_to_bucket(exported))  # а здесь порядок следует из передачи имени файла


user_engagement_segments()
