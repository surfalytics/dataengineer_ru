#!/usr/bin/env python3
"""Chapter 2 (data lakehouse on Iceberg) diagrams. Usage: ch02_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main diagram, two systems + ETL vs one lakehouse (book text, no figure)
D["ch02-lakehouse-vs-two-systems"] = dict(items=[
    T("Два отдельных хранилища и ETL между ними", 0, -50, 22, "#e03131"),
    N("s1", "Источники\nMySQL, события,\nCRM", 0, 0, "n", 240, 120),
    N("lk", "data lake\nсырые файлы, дёшево\nнет транзакций", 340, 0, "y", 240, 120),
    N("etl", "ETL pipeline\nнужно планировать\nи мониторить", 680, 0, "r", 240, 120),
    N("dw", "data warehouse\nACID, схема, дорого\nтолько структура", 1020, 0, "p", 240, 120),
    N("bi", "BI-отчёты", 1360, 0, "n", 240, 120),
    N("ml", "Data science\nи ML", 340, 190, "n", 240, 80),
    T("Одна платформа: lakehouse", 0, 340, 22, "#2f9e44"),
    N("s2", "Источники\nMySQL, события,\nCRM", 0, 400, "n", 240, 120),
    N("lh", "lakehouse\nфайлы в объектном хранилище\n+ формат таблиц Iceberg\nACID, схема, оптимизация", 340, 400, "db", 340, 120),
    N("use", "BI, ML и GenAI\nна одной копии данных", 780, 400, "g", 300, 120),
], edges=[E("s1", "lk"), E("lk", "etl"), E("etl", "dw"), E("dw", "bi"), E("lk", "ml", dashed=True),
          E("s2", "lh"), E("lh", "use")])

# own: layers of a table format (book: text about metadata file, snapshot, partition folders)
D["ch02-table-format-layers"] = dict(items=[
    N("eng", "Движок\nSpark или PyIceberg\nзапрос к таблице", 0, 0, "p", 240, 130),
    N("cat", "Каталог\nуказатель на текущий\nфайл метаданных", 340, 0, "pu", 240, 130),
    N("meta", "Файл метаданных\nсхема, partition spec,\nссылка на snapshot", 680, 0, "y", 240, 130),
    N("snap", "Snapshot\nсписок файлов\nодной версии таблицы", 1020, 0, "g", 240, 130),
    N("files", "Файлы Parquet\nв объектном хранилище\nпо папкам partition", 1360, 0, "db", 240, 130),
    T("Формат таблиц — это метаданные поверх файлов. Сами данные остаются обычными Parquet", 0, 190, 18, "#495057"),
], edges=[E("eng", "cat"), E("cat", "meta"), E("meta", "snap"), E("snap", "files")])

# book Figure 2-1: runtime representation of the lakehouse architecture
D["ch02-lab-architecture"] = dict(items=[
    N("jup", "Jupyter Notebook\nlocalhost:8888", 0, 0, "n", 240, 110),
    N("spark", "Контейнер spark-iceberg\nSpark + Iceberg\n+ PyIceberg", 340, 0, "p", 280, 130),
    N("rest", "REST catalog\nlocalhost:8181\nметаданные таблиц", 760, 0, "pu", 240, 130),
    N("minio", "MinIO\nbucket warehouse\nлокально :9001", 760, 270, "db", 240, 130),
    N("mc", "Клиент mc\nсоздаёт bucket\nпри старте", 1100, 270, "n", 240, 130),
    T("Spark пишет файлы данных прямо в MinIO, а каталог хранит только метаданные", 0, 450, 18, "#495057"),
], edges=[E("jup", "spark"), E("spark", "rest"), E("rest", "minio"), E("spark", "minio"), E("mc", "minio", dashed=True)])

# book Figures 2-5, 2-6: metadata file and partition folders in MinIO; own explanation of hidden partitioning
D["ch02-hidden-partitioning"] = dict(items=[
    N("rows", "10 строк users\nAshford, Harper, Whitmore,\nJohannsson, Jackson, ...", 0, 0, "db", 280, 160),
    N("tr", "truncate(1, last_name)\nпервая буква фамилии\nколонки в таблице нет", 400, 0, "pu", 280, 160),
    N("fold", "Папки в data\nlast_name_trunc = A, F, G, H,\nJ (2 строки), M (2 строки),\nS, W", 800, 0, "y", 340, 160),
    N("q", "Запрос\nlast_name LIKE 'M%'", 400, 300, "p", 280, 100),
    N("sel", "Читаем только\nlast_name_trunc = M", 800, 300, "g", 340, 100),
], edges=[E("rows", "tr"), E("tr", "fold"), E("q", "sel"), E("sel", "fold", dashed=True)])

if __name__ == "__main__":
    run_all(D)
