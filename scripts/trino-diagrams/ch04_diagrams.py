#!/usr/bin/env python3
"""Глава 4 (Trino): диаграммы. Usage: python3 scripts/trino-diagrams/ch04_diagrams.py [name ...]"""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"

# ---------- Fig 4-1, 4-2, 4-4: coordinator, workers, источники ----------
D["ch04-cluster"] = dict(items=[
    N("client", "Клиент\nCLI, JDBC, Python", 0, 180, "p", 240, 100),
    Z("coordinator", 340, 60, 340, 340),
    N("coord", "coordinator\nразбор, план, раздача task", 380, 100, "g", 260, 110),
    N("disc", "discovery service\nworker регистрируются тут", 380, 260, "y", 260, 100),
    Z("Рабочие узлы", 800, -60, 300, 620),
    N("w1", "worker 1", 830, 0, "g", 240, 90),
    N("w2", "worker 2", 830, 200, "g", 240, 90),
    N("w3", "worker 3", 830, 400, "g", 240, 90),
    N("s1", "Источник A\n(объектное хранилище)", 1260, 0, "db", 260, 90),
    N("s2", "Источник B\n(РСУБД)", 1260, 200, "db", 260, 90),
    N("s3", "Источник C\n(Kafka, NoSQL)", 1260, 400, "db", 260, 90),
    T("Всё общение идёт по HTTP/HTTPS (REST). worker обмениваются данными друг с другом.", 0, 620, 20, GRAY),
], edges=[E("client", "coord"), E("coord", "w1"), E("coord", "w2"), E("coord", "w3"),
          E("w1", "w2", dashed=True), E("w2", "w3", dashed=True),
          E("w1", "s1"), E("w2", "s2"), E("w3", "s3"), E("disc", "w3", dashed=True)])

# ---------- Fig 4-5, 4-7: SPI ----------
D["ch04-spi"] = dict(items=[
    Z("coordinator", -20, -60, 380, 450),
    N("meta", "metadata SPI\nтаблицы, столбцы, типы", 0, 0, "p", 340, 100),
    N("stat", "statistics SPI\nчисло строк, размеры", 0, 130, "p", 340, 100),
    N("loc", "data location SPI\nделит таблицу на splits", 0, 260, "p", 340, 100),
    Z("worker", -20, 430, 380, 170),
    N("stream", "data stream SPI\nчтение данных в pages", 0, 470, "p", 340, 100),
    N("conn", "connector\nреализует SPI\nскрывает детали источника", 560, 170, "g", 300, 160),
    N("src", "Источник данных\nфайлы, СУБД, API", 1060, 190, "db", 280, 120),
    T("Trino вызывает один и тот же интерфейс. Как достать данные, решает connector.", 0, 640, 20, GRAY),
], edges=[E("meta", "conn"), E("stat", "conn"), E("loc", "conn"), E("stream", "conn"),
          E("conn", "src")])

# ---------- Fig 4-6, 4-8, 4-9: от SQL до stage и task ----------
D["ch04-plan-stages"] = dict(items=[
    N("sql", "SQL-текст", 0, 0, "y", 240, 100),
    N("parse", "Разбор и анализ\nсинтаксис, имена, типы", 330, 0, "p", 260, 100),
    N("plan", "План запроса\nдерево операций", 680, 0, "p", 260, 100),
    N("dplan", "Распределённый план\nfragments", 1030, 0, "g", 260, 100),
    N("st2", "stage 2\nчитает данные\n(source)", 330, 250, "g", 260, 110),
    N("st1", "stage 1\nсоединение, агрегация", 680, 250, "g", 260, 110),
    N("st0", "stage 0\nитог для клиента", 1030, 250, "g", 260, 110),
    N("t2", "много task\nна разных worker", 330, 500, "db", 260, 100),
    N("t1", "много task\nна разных worker", 680, 500, "db", 260, 100),
    N("t0", "один task", 1030, 500, "db", 260, 100),
    T("stage - часть плана, task - работа stage на одном worker. Данные идут от source к stage 0.", 0, 660, 20, GRAY),
], edges=[E("sql", "parse"), E("parse", "plan"), E("plan", "dplan"), E("dplan", "st0"),
          E("st2", "st1"), E("st1", "st0"),
          E("st2", "t2"), E("st1", "t1"), E("st0", "t0")])

# ---------- Fig 4-10, 4-11: split, driver, operator ----------
D["ch04-task-driver"] = dict(items=[
    N("spA", "split A\nчасть файла", 0, 0, "y", 220, 90),
    N("spB", "split B\nчасть файла", 0, 190, "y", 220, 90),
    Z("task на worker", 330, -60, 740, 400),
    N("d1", "driver 1\nscan, filter, partial aggregation", 370, 0, "g", 340, 90),
    N("d2", "driver 2\nscan, filter, partial aggregation", 370, 190, "g", 340, 90),
    N("buf", "output buffer\npages", 820, 95, "p", 220, 100),
    N("ex", "exchange\nследующий stage читает pages", 1200, 95, "pu", 260, 100),
    T("Один split - один driver. driver - цепочка operator. Между stage данные идут как pages.", 0, 400, 20, GRAY),
], edges=[E("spA", "d1"), E("spB", "d2"), E("d1", "buf"), E("d2", "buf"), E("buf", "ex")])

# ---------- Fig 4-12 и distributed ----------
D["ch04-join-strategies"] = dict(items=[
    Z("Broadcast join", -20, -60, 640, 470),
    N("bb", "build side\nмаленькая таблица", 190, 0, "y", 240, 100),
    N("bw1", "worker 1\nвся build\n+ часть probe", 0, 250, "g", 180, 120),
    N("bw2", "worker 2\nвся build\n+ часть probe", 210, 250, "g", 180, 120),
    N("bw3", "worker 3\nвся build\n+ часть probe", 420, 250, "g", 180, 120),
    Z("Distributed join", 700, -60, 640, 470),
    N("db", "build + probe\nделим по hash ключа", 900, 0, "y", 240, 100),
    N("dw1", "worker 1\nключи mod 3 = 0\nчасть build и probe", 720, 250, "g", 180, 120),
    N("dw2", "worker 2\nключи mod 3 = 1\nчасть build и probe", 930, 250, "g", 180, 120),
    N("dw3", "worker 3\nключи mod 3 = 2\nчасть build и probe", 1140, 250, "g", 180, 120),
    T("Broadcast: копия build на каждом worker. Distributed: каждому worker своя доля обеих таблиц.", 0, 450, 20, GRAY),
], edges=[E("bb", "bw1"), E("bb", "bw2"), E("bb", "bw3"),
          E("db", "dw1"), E("db", "dw2"), E("db", "dw3")])

# ---------- Наша схема: что делают правила оптимизации ----------
D["ch04-optimizer-steps"] = dict(items=[
    N("s0", "Начальный план\nтри CrossJoin\nΩ(N × O × C)", 0, 0, "r", 250, 130),
    N("s1", "Predicate pushdown\nFilter + CrossJoin\n→ InnerJoin\nΘ(N × O)", 330, 0, "y", 250, 130),
    N("s2", "Cross join elimination\nменяем порядок таблиц\nΘ(O)", 660, 0, "y", 250, 130),
    N("s3", "TopN и partial aggregation\nменьше строк и памяти", 990, 0, "y", 250, 130),
    N("s4", "Cost-based optimizer\nпорядок и тип join\nпо статистике", 1320, 0, "g", 250, 130),
    T("N, O, C - число строк в nation, orders, customer. Правила шаг за шагом делают план дешевле.", 0, 200, 20, GRAY),
], edges=[E("s0", "s1"), E("s1", "s2"), E("s2", "s3"), E("s3", "s4")])

if __name__ == "__main__":
    run_all(D)
