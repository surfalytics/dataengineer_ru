#!/usr/bin/env python3
"""Chapter 11 (Ad hoc queries with Amazon Athena) diagrams. Usage: ch11_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- main: Athena between consumers and data ----------
D["ch11-athena-map"] = dict(items=[
    N("c1", "Аналитики и\nBI-инструменты (SQL)", 0, 0, "p", 280, 90),
    N("c2", "Дата-инженеры\n(Spark-ноутбуки)", 340, 0, "p", 280, 90),
    N("c3", "ETL-задачи и\nприложения", 680, 0, "p", 280, 90),
    N("wg", "Workgroup: свои лимиты, шифрование, история запросов, права IAM", 0, 170, "y", 960, 90),
    N("ath", "Amazon Athena: SQL-движок (Presto/Trino)\nи Spark, без серверов", 240, 340, "pu", 480, 100),
    N("cat", "AWS Glue Data Catalog:\nтаблицы и схемы", 0, 530, "g", 280, 90),
    N("s3", "Файлы в S3 data lake:\nParquet, Iceberg, CSV", 340, 530, "g", 280, 90),
    N("ext", "Lambda-коннекторы:\nдругие базы и сервисы", 680, 530, "g", 280, 90),
], edges=[E("c1", "wg"), E("c2", "wg"), E("c3", "wg"), E("wg", "ath"),
          E("ath", "cat"), E("ath", "s3"), E("ath", "ext")])

# ---------- how to make queries cheaper ----------
D["ch11-optimize"] = dict(items=[
    T("Оптимизируем данные", 0, -45, 20, "#1971c2"),
    N("raw", "Сырые CSV и JSON", 0, 0, "r", 250, 100),
    N("pq", "Parquet:\nCTAS или Glue job", 320, 0, "g", 250, 100),
    N("part", "partition:\nyear / month / day", 640, 0, "g", 250, 100),
    N("size", "Файлы от 128 МБ,\nбез мелочи", 960, 0, "g", 250, 100),
    T("Оптимизируем запросы", 0, 195, 20, "#1971c2"),
    N("q1", "В SELECT только\nнужные колонки", 0, 245, "p", 250, 100),
    N("q2", "Приблизительные\nфункции: approx_distinct", 320, 245, "p", 250, 100),
    N("q3", "Reuse query results\n(по умолчанию 60 минут)", 640, 245, "p", 250, 100),
    N("res", "Меньше байт\nпросканировано:\nбыстрее и дешевле", 1320, 70, "y", 280, 150),
], edges=[E("raw", "pq"), E("pq", "part"), E("part", "size"), E("size", "res"), E("q3", "res")])

# ---------- partition pruning ----------
D["ch11-partition-pruning"] = dict(items=[
    N("root", "sales/", 0, 150, "p", 180, 70),
    N("y", "YEAR=2023", 240, 150, "p", 180, 70),
    N("m9", "MONTH=9", 480, 60, "p", 180, 70),
    N("m10", "MONTH=10", 480, 270, "p", 180, 70),
    N("d29", "DAY=29: sales1.parquet", 720, 0, "n", 260, 70),
    N("d30", "DAY=30: sales1.parquet", 720, 120, "g", 260, 70),
    N("d1", "DAY=1: sales1.parquet", 720, 230, "n", 260, 70),
    N("d2", "DAY=2: sales1.parquet", 720, 340, "n", 260, 70),
    N("q", "WHERE YEAR = '2023'\nAND MONTH = '9'\nAND DAY = '30'", 1120, 105, "y", 300, 100),
    T("Athena читает 1 файл из 4, остальные пропускает", 720, 450, 18, "#2f9e44"),
], edges=[E("root", "y"), E("y", "m9"), E("y", "m10"), E("m9", "d29"), E("m9", "d30"),
          E("m10", "d1"), E("m10", "d2"), E("q", "d30", dashed=True)])

# ---------- Figure 11.1: Athena federated query ----------
D["ch11-federation"] = dict(items=[
    N("an", "Аналитик:\nодин SQL-запрос", 0, 235, "p", 240, 100),
    N("ath", "Amazon Athena", 320, 235, "pu", 260, 100),
    N("s3", "S3: мастер-данные о клиентах", 1180, 272, "g", 300, 66),
    N("l1", "Lambda-коннектор\nJDBC", 700, 170, "y", 300, 90),
    N("l2", "Lambda-коннектор\nDynamoDB", 700, 360, "y", 300, 90),
    N("l3", "Lambda-коннектор\nJDBC (Redshift)", 700, 510, "y", 300, 90),
    N("aur", "Aurora: текущие заказы", 1180, 170, "g", 300, 90),
    N("ddb", "DynamoDB: отслеживание\nдоставки", 1180, 360, "g", 300, 90),
    N("rs", "Redshift: каталог\nтоваров", 1180, 510, "g", 300, 90),
], edges=[E("an", "ath"), E("ath", "s3"), E("ath", "l1"), E("ath", "l2"), E("ath", "l3"),
          E("l1", "aur"), E("l2", "ddb"), E("l3", "rs")])

# ---------- workgroup controls ----------
D["ch11-workgroup-controls"] = dict(items=[
    N("wg", "Athena workgroup", 400, 0, "pu", 400, 80),
    N("c1", "Лимит на запрос\n(per query)", 0, 170, "y", 260, 90),
    N("c2", "Лимит на workgroup\nза период", 340, 170, "y", 260, 90),
    N("c3", "Правила для всех:\nresult location, шифрование,\noverride client-side", 680, 170, "y", 260, 100),
    N("c4", "Provisioned\ncapacity (DPU)", 1020, 170, "y", 260, 90),
    N("r1", "Запрос отменён,\nплатим за прочитанное", 0, 360, "r", 260, 90),
    N("r2", "SNS: письмо\nадминистратору", 340, 360, "g", 260, 90),
    N("r3", "Lambda: STATE = DISABLED,\nновые запросы не идут", 340, 520, "r", 260, 100),
    N("r4", "Результаты в своём S3\nпод IAM-правами команды", 680, 360, "g", 260, 90),
    N("r5", "Платим за DPU-часы,\nа не за байты", 1020, 360, "g", 260, 90),
], edges=[E("wg", "c1"), E("wg", "c2"), E("wg", "c3"), E("wg", "c4"),
          E("c1", "r1"), E("c2", "r2"), E("r2", "r3"), E("c3", "r4"), E("c4", "r5")])

if __name__ == "__main__":
    run_all(D)
