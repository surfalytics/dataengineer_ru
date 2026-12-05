#!/usr/bin/env python3
"""Глава 11 (Trino): диаграммы. Usage: python3 scripts/trino-diagrams/ch11_diagrams.py [name ...]"""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"

# ---------- Карта интеграций ----------
D["ch11-integrations-map"] = dict(items=[
    Z("Кто ходит в Trino", -20, -60, 320, 520),
    N("bi", "BI и SQL-редакторы\nSuperset, Tableau, DBeaver", 0, 0, "p", 280, 100),
    N("orch", "Пайплайны\nAirflow, dbt, Flink", 0, 170, "p", 280, 100),
    N("custom", "Свои программы\nPython, R, HTTP", 0, 340, "p", 280, 100),
    Z("Trino", 420, -60, 320, 520),
    N("trino", "Trino\ncoordinator + worker", 440, 130, "g", 280, 120),
    N("cache", "Кэш хранилища\nна worker", 440, 330, "y", 280, 90),
    Z("Источники данных", 860, -60, 340, 520),
    N("s3", "Объектное хранилище\nHive, Iceberg, Delta", 880, 20, "db", 300, 90),
    N("rdb", "РСУБД и NoSQL", 880, 190, "db", 300, 90),
    N("glue", "Метаданные\nHive Metastore, Glue", 880, 340, "db", 300, 90),
    T("Через JDBC, ODBC, CLI или HTTP-протокол coordinator подключается всё: от BI до своего кода.", 0, 500, 20, GRAY),
], edges=[E("bi", "trino"), E("orch", "trino"), E("custom", "trino"),
          E("trino", "s3"), E("trino", "rdb"), E("trino", "glue"), E("cache", "s3")])

# ---------- Figure 11-1: Amazon Athena ----------
D["ch11-athena"] = dict(items=[
    N("cli", "Клиенты\nAWS CLI, консоль, JDBC, ODBC", 0, 130, "p", 300, 100),
    Z("Amazon Athena (serverless)", 440, -60, 380, 440),
    N("api", "REST API", 480, 0, "y", 300, 80),
    N("trino", "Trino\n+ Hive connector", 480, 140, "g", 300, 100),
    N("res", "Результат\nCSV в S3", 480, 280, "db", 300, 80),
    N("glue", "AWS Glue\nData Catalog", 960, 0, "db", 280, 90),
    N("s3", "Данные\nAmazon S3", 960, 250, "db", 280, 90),
    T("Платите за объём данных, прочитанных из S3. Своих серверов нет, но нет и контроля над Trino.", 0, 440, 20, GRAY),
], edges=[E("cli", "api"), E("api", "trino"), E("trino", "res"), E("trino", "glue"), E("trino", "s3")])

# ---------- Наш: пайплайн от сырых данных до дашборда ----------
D["ch11-pipeline"] = dict(items=[
    N("src", "Исходные данные\nбазы, файлы, Kafka", 440, 330, "db", 260, 100),
    N("af", "Airflow\nрасписание и порядок шагов", 0, 120, "p", 280, 100),
    N("tr", "Trino\nSQL-шаги: CTAS, INSERT", 440, 120, "g", 280, 100),
    N("tab", "Готовая таблица\nдля людей и моделей", 880, 120, "db", 280, 100),
    N("ss", "Superset\nотчёты и дашборды", 880, 330, "y", 280, 100),
    T("Airflow только запускает и следит. Работу делает Trino. Результат читают через тот же Trino.", 0, 480, 20, GRAY),
], edges=[E("af", "tr", "запускает"), E("src", "tr", "читает"), E("tr", "tab", "пишет"), E("tab", "ss")])

if __name__ == "__main__":
    run_all(D)
