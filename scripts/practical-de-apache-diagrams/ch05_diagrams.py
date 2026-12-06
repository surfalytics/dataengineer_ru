#!/usr/bin/env python3
"""Chapter 5 (ETL orchestration with Airflow) diagrams. Usage: ch05_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main diagram, the whole OneShop DAG (book: text of "Breaking Down the Airflow DAG File")
D["ch05-segments-dag"] = dict(items=[
    Z("DAG user_engagement_segments_dag, расписание @daily", 300, -70, 1620, 230),
    N("silver", "Таблицы silver\nusers,\npageviews_by_items", 0, 0, "db", 240, 90),
    N("seg", "segment_users\nTrinoOperator: SQL", 380, 0, "p", 240, 90),
    N("exp", "export_to_csv\nPythonOperator", 740, 0, "p", 240, 90),
    N("upl", "upload_to_minio\nPythonOperator", 1100, 0, "p", 240, 90),
    N("not", "notify_success\nEmailOperator", 1460, 0, "p", 240, 90),
    N("gold", "Таблица gold\nuser_engagement_segments", 380, 260, "g", 240, 90),
    N("bkt", "bucket customer-segments\nsegmented_users_ДАТА.csv", 1100, 260, "y", 240, 90),
    N("mail", "Письмо команде\nмаркетинга (MailHog)", 1460, 260, "g", 240, 90),
], edges=[E("silver", "seg", "читает"), E("seg", "exp", ">>"), E("exp", "upl", ">>"), E("upl", "not", ">>"),
          E("seg", "gold", dashed=True), E("upl", "bkt", dashed=True), E("not", "mail", dashed=True)])

# own: Airflow components (book: "Airflow's Architecture and Components")
D["ch05-airflow-architecture"] = dict(items=[
    N("dags", "Папка dags\nPython-файлы DAG", 0, 0, "n", 240, 100),
    N("sch", "Scheduler\nзапускает DAG\nпо расписанию", 380, 0, "p", 240, 100),
    N("exe", "Executor\nрешает, как\nзапускать task", 760, 0, "y", 240, 100),
    N("wrk", "Workers\nвыполняют task", 1140, 0, "g", 240, 100),
    N("db", "База метаданных\nсостояние DAG\nи task", 380, 260, "db", 240, 100),
    N("web", "Webserver\nUI: DAG, статусы,\nлоги", 760, 260, "p", 240, 100),
    N("usr", "Инженер\nв браузере", 1140, 260, "n", 240, 100),
    T("LocalExecutor: task идут на той же машине. CeleryExecutor и KubernetesExecutor: на других узлах", 0, 430, 18, "#495057"),
], edges=[E("dags", "sch", "читает"), E("sch", "exe", "task"), E("exe", "wrk", "запуск"),
          E("sch", "db", dashed=True), E("web", "db", "читает", dashed=True), E("usr", "web", "UI")])

# own: concepts (book: "DAGs and Airflow Concepts")
D["ch05-dag-concepts"] = dict(items=[
    Z("DAG: граф задач без циклов", 420, -70, 1260, 440),
    N("op", "Operator: шаблон задачи\nPythonOperator\nBashOperator\nEmailOperator\nSQL-варианты", 0, 20, "y", 260, 170),
    N("ta", "task A\nзапрос в базу", 480, 0, "p", 240, 90),
    N("tb", "task B\nPython-функция", 880, 0, "p", 240, 90),
    N("tc", "task C\nписьмо", 1280, 0, "p", 240, 90),
    N("xc", "XCom\nмаленький результат,\nнапример имя файла", 880, 190, "pu", 240, 100),
    N("sn", "Sensor\nждёт файл\nили таблицу", 480, 190, "n", 240, 100),
    T("Порядок: A >> B >> C. Sensor и XCom тоже живут внутри DAG", 480, 330, 18, "#495057"),
], edges=[E("op", "ta", "создаёт"), E("ta", "tb", ">>"), E("tb", "tc", ">>"),
          E("tb", "xc", dashed=True), E("sn", "ta", dashed=True)])

# own: failure stops downstream (book: "ensures tasks execute in proper order... if any task fails, execution stops")
D["ch05-failure-stops"] = dict(items=[
    N("s1", "segment_users\nsuccess", 0, 0, "g", 240, 90),
    N("s2", "export_to_csv\nsuccess", 380, 0, "g", 240, 90),
    N("s3", "upload_to_minio\nfailed:\nMinIO недоступен", 760, 0, "r", 240, 90),
    N("s4", "notify_success\nupstream_failed\nне запускается", 1140, 0, "n", 240, 90),
    N("fix", "Чиним причину и\nзапускаем DAG снова", 760, 220, "y", 240, 90),
    N("ok", "Маркетинг не получает\nписьмо про неполные данные", 1140, 220, "g", 240, 90),
    T("Каждый task зависит от прошлого: упавший шаг останавливает всё, что стоит после него", 0, 150, 18, "#495057"),
], edges=[E("s1", "s2", ">>"), E("s2", "s3", ">>"), E("s3", "s4", ">>"),
          E("s3", "fix", dashed=True), E("s4", "ok", dashed=True)])

if __name__ == "__main__":
    run_all(D)
