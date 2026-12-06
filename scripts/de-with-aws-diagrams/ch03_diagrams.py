#!/usr/bin/env python3
"""Chapter 3 (AWS toolkit) diagrams. Usage: ch03_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- main: карта сервисов (вся глава) ----------
D["ch03-toolkit-map"] = dict(items=[
    N("src", "Источники:\nбазы, потоки, SaaS,\nфайлы, локальные\nхранилища", 0, 0, "p", 230, 130),
    N("ing", "Приём:\nDMS, Kinesis, MSK,\nAppFlow, Transfer Family,\nDataSync, Snow, Glue", 300, 0, "y", 250, 130),
    N("lake", "S3 (`data lake`)\n+ Glue Data Catalog", 620, 0, "g", 230, 130),
    N("tr", "Преобразование:\nLambda, Glue, DataBrew,\nEMR", 920, 0, "pu", 230, 130),
    N("con", "Потребление:\nAthena, Redshift,\nQuickSight", 1220, 0, "q", 230, 130),
    N("orch", "Оркестрация: Glue workflows, Step Functions, MWAA", 300, 240, "r", 850, 80),
], edges=[E("src", "ing"), E("ing", "lake"), E("lake", "tr"), E("tr", "con"),
          E("orch", "ing", dashed=True), E("orch", "tr", dashed=True)])

# ---------- Fig 3.2-3.3: файлы в S3 -> crawler -> каталог -> потребители ----------
D["ch03-catalog-crawler"] = dict(items=[
    N("s3", "S3: префикс hr/employees,\n20 файлов CSV", 0, 90, "p", 260, 110),
    N("cr", "Glue crawler:\nчитает часть файлов,\nвыводит схему", 360, 90, "y", 260, 110),
    N("cat", "Glue Data Catalog\nбаза HR, таблица employee:\nстолбцы, типы,\nпуть в S3, формат CSV", 720, 60, "g", 300, 170),
    N("a1", "Athena:\nSQL по S3", 1160, 0, "q", 220, 80),
    N("a2", "EMR:\nтаблицы в коде", 1160, 130, "q", 220, 80),
    N("a3", "Glue ETL:\nтаблицы в коде", 1160, 260, "q", 220, 80),
], edges=[E("s3", "cr"), E("cr", "cat"), E("cat", "a1"), E("cat", "a2"), E("cat", "a3")])

# ---------- Fig 3.6: автомат Step Functions ----------
D["ch03-step-functions"] = dict(items=[
    N("ev", "EventBridge:\nфайл загружен в S3", 0, 100, "p", 240, 90),
    N("lam", "Process Incoming File\n(Lambda)", 320, 100, "y", 240, 90),
    N("ch", "Did Job Succeed?\n(Choice)", 640, 100, "pu", 240, 90),
    N("ok", "Start Glue Crawler", 1080, 0, "g", 240, 80),
    N("done", "Успех", 1440, 0, "g", 160, 80),
    N("err", "Publish Error via SNS", 1080, 200, "r", 240, 80),
    N("fail", "Ошибка", 1440, 200, "r", 160, 80),
], edges=[E("ev", "lam"), E("lam", "ch"), E("ch", "ok", "succeeded"), E("ch", "err", "иначе"),
          E("ok", "done"), E("err", "fail")])

# ---------- Fig 3.7: Redshift + Spectrum ----------
D["ch03-redshift-spectrum"] = dict(items=[
    Z("Кластер Redshift", 330, -40, 760, 330),
    N("cl", "SQL-клиент\n(JDBC, ODBC)", 0, 60, "p", 220, 90),
    N("ld", "Leader node:\nразбор, план запроса", 370, 60, "y", 260, 90),
    N("cn", "Compute nodes:\ncurrent_sales\n(12 месяцев)", 790, 60, "g", 260, 90),
    N("gc", "Glue Data Catalog:\nописание historical_sales", 790, 360, "pu", 260, 90),
    N("sp", "Redshift Spectrum:\nтысячи узлов EC2", 1250, 60, "q", 260, 90),
    N("s3", "S3: файлы\nhistorical_sales\n(10 лет)", 1250, 360, "p", 260, 100),
], edges=[E("cl", "ld"), E("ld", "cn"), E("cn", "sp"), E("cn", "gc", dashed=True),
          E("sp", "s3")])

if __name__ == "__main__":
    run_all(D)
