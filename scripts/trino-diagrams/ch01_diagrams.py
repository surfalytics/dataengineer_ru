#!/usr/bin/env python3
"""Глава 1 (Trino): диаграммы. Usage: python3 scripts/trino-diagrams/ch01_diagrams.py [name ...]"""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"

# ---------- Fig 1-3 / 1-4: SQL-on-Anything ----------
D["ch01-sql-on-anything"] = dict(items=[
    Z("Клиенты (SQL)", -20, -60, 300, 420),
    N("bi", "BI и дашборды", 0, 0, "p", 260, 80),
    N("cli", "CLI и JDBC", 0, 150, "p", 260, 80),
    N("an", "Аналитики и скрипты", 0, 300, "p", 260, 80),
    Z("Trino: слой вычислений", 400, -60, 340, 420),
    N("trino", "Trino\ncoordinator + worker\nодин ANSI SQL", 430, 120, "g", 280, 140),
    Z("Источники данных: слой хранения", 860, -60, 340, 420),
    N("s3", "Объектное хранилище\n(S3, HDFS): Hive, Iceberg, Delta", 880, -20, "db", 300, 80),
    N("rdb", "РСУБД\n(PostgreSQL, MySQL, Oracle)", 880, 110, "db", 300, 80),
    N("nosql", "NoSQL и потоки\n(Cassandra, MongoDB, Kafka)", 880, 240, "db", 300, 80),
], edges=[E("bi", "trino"), E("cli", "trino"), E("an", "trino"),
          E("trino", "s3"), E("trino", "rdb"), E("trino", "nosql")])

# ---------- Federated query ----------
D["ch01-federated-query"] = dict(items=[
    N("q", "Один SQL-запрос\nJOIN из трёх систем", 0, 150, "y", 280, 110),
    N("t", "Trino", 400, 150, "g", 220, 110),
    N("a", "Клики пользователей\nобъектное хранилище", 760, -40, "db", 320, 90),
    N("b", "Клиенты\nPostgreSQL", 760, 155, "db", 320, 90),
    N("c", "Профили\nkey-value хранилище", 760, 350, "db", 320, 90),
    T("Данные не копируют в склад: Trino читает их там, где они лежат, и соединяет у себя.", 0, 480, 20, GRAY),
], edges=[E("q", "t"), E("t", "a"), E("t", "b"), E("t", "c")])

# ---------- Separation of storage and compute ----------
D["ch01-compute-storage"] = dict(items=[
    Z("Вычисления: масштабируются отдельно", -20, -60, 700, 260),
    N("w1", "worker", 0, 20, "g", 180, 80), N("w2", "worker", 220, 20, "g", 180, 80),
    N("w3", "worker (добавили под нагрузку)", 440, 20, "y", 200, 80),
    Z("Хранение: данные остаются на месте", -20, 340, 700, 260),
    N("d1", "Объектное\nхранилище", 0, 420, "db", 180, 90),
    N("d2", "РСУБД", 220, 420, "db", 180, 90),
    N("d3", "NoSQL", 440, 420, "db", 200, 90),
    T("Trino не хранит данные. Число worker меняют по спросу, данные не двигают.", 0, 640, 20, GRAY),
], edges=[E("w1", "d1"), E("w2", "d2"), E("w3", "d3")])

if __name__ == "__main__":
    run_all(D)
