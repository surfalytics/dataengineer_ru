#!/usr/bin/env python3
"""Глава 6 (Trino): диаграммы. Usage: python3 scripts/trino-diagrams/ch06_diagrams.py [name ...]"""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"

# ---------- Fig 6-1: Trino и PostgreSQL через JDBC ----------
D["ch06-postgres-jdbc"] = dict(items=[
    N("cl", "Клиент\nSELECT ... FROM airport", 0, 150, "p", 220, 100),
    Z("Кластер Trino", 330, -40, 640, 380),
    N("co", "coordinator\nпринимает запрос,\nстроит план", 370, 20, "g", 240, 110),
    N("wk", "worker\nconnector PostgreSQL\n(внутри JDBC-драйвер)", 370, 230, "g", 240, 110),
    N("pg", "PostgreSQL\nвыполняет запрос\nсам", 1120, 230, "db", 240, 110),
    T("1. Клиент шлёт запрос на coordinator.   2. Coordinator отдаёт работу worker.", 0, 410, 18, GRAY),
    T("3. Connector отправляет запрос в PostgreSQL по JDBC.   4. Результат возвращается, Trino переводит его в свой формат.", 0, 445, 18, GRAY),
], edges=[E("cl", "co"), E("co", "wk", "работа"), E("wk", "pg", "JDBC")])

# ---------- Fig 6-2: несколько JDBC-соединений ----------
D["ch06-jdbc-connections"] = dict(items=[
    N("wk", "worker\nJOIN двух таблиц\nделает Trino", 0, 130, "g", 260, 120),
    N("c1", "JDBC-соединение 1\nтаблица orders", 420, 20, "y", 260, 90),
    N("c2", "JDBC-соединение 2\nтаблица customers", 420, 260, "y", 260, 90),
    N("pg", "PostgreSQL\nоба соединения идут параллельно", 840, 130, "db", 300, 120),
    T("Одно соединение на таблицу. Внутри одной таблицы данные читаются в один поток.", 0, 420, 18, GRAY),
], edges=[E("wk", "c1"), E("wk", "c2"), E("c1", "pg"), E("c2", "pg")])

# ---------- Query pushdown ----------
D["ch06-pushdown"] = dict(items=[
    N("q", "Запрос в Trino\nWHERE country = 'US'\nGROUP BY state", 0, 120, "p", 280, 130),
    Z("Уходит в PostgreSQL (pushdown)", 420, -60, 400, 250),
    N("pd1", "Фильтр\ncountry = 'US'", 450, 10, "g", 340, 70),
    N("pd2", "Нужные столбцы\nтолько state", 450, 110, "g", 340, 70),
    Z("Остаётся в Trino", 420, 260, 400, 160),
    N("tr", "GROUP BY state\nсчёт строк на worker", 450, 310, "y", 340, 80),
    T("Чтобы и агрегат считала база, создайте в ней view: Trino увидит её как обычную таблицу.", 0, 470, 18, GRAY),
], edges=[E("q", "pd1"), E("q", "tr")])

# ---------- Hive connector: метаданные и файлы ----------
D["ch06-hive-connector"] = dict(items=[
    N("tr", "Trino\nHive connector\n(без Hive runtime)", 0, 150, "g", 280, 130),
    N("hms", "Hive Metastore (HMS)\nсхемы, таблицы, столбцы,\nрасположение, формат", 480, 0, "y", 320, 120),
    N("st", "Файлы в хранилище\nHDFS, S3, Azure, GCS, MinIO\nORC, Parquet, Avro", 480, 300, "db", 320, 120),
    T("Метаданные берём из HMS, данные читаем прямо из файлов. Hive как движок не нужен.", 0, 470, 18, GRAY),
], edges=[E("tr", "hms", "что и где лежит"), E("tr", "st", "читает и пишет файлы")])

if __name__ == "__main__":
    run_all(D)
