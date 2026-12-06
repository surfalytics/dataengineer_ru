#!/usr/bin/env python3
"""Chapter 1 (foundational data engineering concepts) diagrams. Usage: ch01_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# book Figure 1-1: the data engineering lifecycle (main diagram)
D["ch01-lifecycle"] = dict(items=[
    N("src", "Источники\nCRM, продажи,\nHR, сайт", 0, 0, "n", 240, 120),
    N("ing", "1. Загрузка\n(ingestion)\nbatch, stream, hybrid", 340, 0, "p", 240, 120),
    N("prc", "2. Обработка\nочистка, обогащение,\nагрегаты, features", 680, 0, "y", 240, 120),
    N("sto", "3. Хранение\nстолбцовые форматы,\nwarehouse, lake, lakehouse", 1020, 0, "db", 260, 120),
    N("srv", "4. Выдача\n(serving)\nSQL, BI, API, отчёты", 1380, 0, "g", 240, 120),
    N("n1", "Проверки качества,\nschema evolution,\nback pressure", 340, 230, "n", 240, 100),
    N("n2", "ETL, ELT,\nstream или\nгибрид", 680, 230, "n", 240, 100),
    N("n3", "Parquet, Avro, ORC,\nпартиции, сжатие", 1020, 230, "n", 260, 100),
    N("n4", "Доступ, мониторинг,\nSLA, governance", 1380, 230, "n", 240, 100),
], edges=[E("src", "ing"), E("ing", "prc"), E("prc", "sto"), E("sto", "srv"),
          E("n1", "ing", dashed=True), E("n2", "prc", dashed=True),
          E("n3", "sto", dashed=True), E("n4", "srv", dashed=True)])

# book Figure 1-2: processed data has many consumers
D["ch01-consumers"] = dict(items=[
    N("hub", "Аналитические\nсистемы\n(warehouse, lake,\nlakehouse)", 0, 190, "db", 260, 150),
    N("c1", "Data scientists и аналитики\nSQL, ноутбуки, Parquet / Arrow", 420, 0, "g", 420, 90),
    N("c2", "BI-команды\nпредагрегаты, OLAP cubes, Tableau / Power BI", 420, 130, "g", 420, 90),
    N("c3", "Приложения и сервисы\nREST, GraphQL, очереди сообщений", 420, 260, "g", 420, 90),
    N("c4", "Бизнес-пользователи\nPDF / Excel, email, self-service", 420, 390, "g", 420, 90),
    N("c5", "Внешние партнёры\nSFTP, API с лимитами, облачное хранилище", 420, 520, "g", 420, 90),
], edges=[E("hub", "c1"), E("hub", "c2"), E("hub", "c3"), E("hub", "c4"), E("hub", "c5")])

# book Figure 1-3: OneShop current architecture
D["ch01-oneshop"] = dict(items=[
    N("web", "Сайт OneShop\nпокупатели смотрят\nи покупают товары", 400, 0, "p", 280, 120),
    N("pg", "PostgreSQL\nusers, items, purchases", 0, 240, "db", 280, 110),
    N("lake", "Data lake на MinIO\nсобытия page view", 800, 240, "y", 280, 110),
    N("gap", "Нет слоя для аналитики:\nIT, Marketing и Support\nждут отчётов и признаков", 400, 460, "r", 280, 120),
], edges=[E("web", "pg"), E("web", "lake"), E("pg", "gap", dashed=True), E("lake", "gap", dashed=True)])

# own: ETL and ELT, the two ways to move data from operational to analytical systems
D["ch01-etl-elt"] = dict(items=[
    T("ETL: преобразуем до загрузки", 0, -50, 22, "#1971c2"),
    N("s1", "Операционная\nсистема", 0, 0, "n", 240, 100),
    N("t1", "Transform\nна отдельном\nсервере", 340, 0, "y", 240, 100),
    N("a1", "Аналитическая\nсистема\n(готовые таблицы)", 680, 0, "db", 240, 100),
    T("ELT: сначала загружаем, потом преобразуем", 0, 200, 22, "#2f9e44"),
    N("s2", "Операционная\nсистема", 0, 250, "n", 240, 100),
    N("l2", "Load\nсырых данных", 340, 250, "p", 240, 100),
    N("a2", "Аналитическая система:\nсырые данные,\nпотом Transform внутри", 680, 250, "db", 280, 110),
], edges=[E("s1", "t1"), E("t1", "a1"), E("s2", "l2"), E("l2", "a2")])

if __name__ == "__main__":
    run_all(D)
