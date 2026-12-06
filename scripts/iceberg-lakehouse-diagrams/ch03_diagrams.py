#!/usr/bin/env python3
"""Глава 3 (Architecting an Apache Iceberg Lakehouse): диаграммы. Usage: python3 scripts/iceberg-lakehouse-diagrams/ch03_diagrams.py [name ...]"""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"

# ---------- Стек главы: от источника до дашборда, по слоям ----------
D["ch03-stack"] = dict(items=[
    N("pg", "PostgreSQL\nисточник данных\n(продажи магазинов)", 0, 0, "p", 280, 120),
    N("sp", "Apache Spark\nчитает Postgres,\nпишет таблицы Iceberg", 440, 0, "y", 280, 120),
    N("ic", "Таблицы Iceberg\nфайлы в MinIO,\nучёт в Nessie", 880, 0, "g", 280, 120),
    N("dr", "Dremio\nSQL и представления\n(views) поверх таблиц", 1320, 0, "y", 280, 120),
    N("ss", "Apache Superset\nграфики и дашборды", 1760, 0, "p", 280, 120),
    N("l1", "Операционная\nсистема", 0, 260, "p", 280, 90),
    N("l2", "Слой ingestion", 440, 260, "y", 280, 90),
    N("l3", "Слой хранения\n+ слой каталога", 880, 260, "g", 280, 90),
    N("l4", "Слой federation", 1320, 260, "y", 280, 90),
    N("l5", "Слой потребления", 1760, 260, "p", 280, 90),
    T("Каждый инструмент занимает один слой lakehouse. Любой из них можно заменить, а таблицы Iceberg останутся теми же.", 0, 420, 20, GRAY),
], edges=[E("pg", "sp"), E("sp", "ic"), E("ic", "dr"), E("dr", "ss")])

# ---------- Что делает запись Spark ----------
D["ch03-write-result"] = dict(items=[
    N("sp", "Spark:\nwriteTo(\"nessie.sales.fashion_sales\")", 0, 160, "y", 340, 120),
    N("mi", "MinIO, bucket warehouse\nParquet: строки таблицы\nJSON: файл метаданных\nAvro: манифесты", 560, 0, "g", 380, 140),
    N("ne", "Nessie (каталог)\nsales.fashion_sales ->\nссылка на текущий\nфайл метаданных", 560, 320, "p", 380, 140),
    N("dr", "Dremio\nнаходит таблицу в каталоге,\nчитает файлы из MinIO", 1160, 160, "y", 340, 120),
], edges=[E("sp", "mi", "файлы"), E("sp", "ne", "фиксация"), E("mi", "dr"), E("ne", "dr")])

# ---------- Отсечение файлов по статистике ----------
if __name__ == "__main__":
    run_all(D)
