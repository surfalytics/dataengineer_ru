#!/usr/bin/env python3
"""Глава 11 (Data Engineering for Beginners): диаграммы. Usage: python3 scripts/de-for-beginners-diagrams/ch11_diagrams.py [name ...]"""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"

# ---------- Пять V big data ----------
D["ch11-five-vs"] = dict(items=[
    N("big", "Big data", 640, 0, "y", 260, 90),
    N("vol", "Volume\nобъём:\nтерабайты и больше", 0, 230, "p", 280, 120),
    N("vel", "Velocity\nскорость:\nданные идут потоком", 320, 230, "p", 280, 120),
    N("var", "Variety\nразнообразие:\nтаблицы, JSON, видео", 640, 230, "p", 280, 120),
    N("ver", "Veracity\nдостоверность:\nошибки, дубли, боты", 960, 230, "p", 280, 120),
    N("val", "Value\nценность:\nинсайты и решения", 1280, 230, "g", 280, 120),
    T("Чем больше данных, тем труднее вытащить из них пользу.", 0, 420, 20, GRAY),
], edges=[E("big", "vol"), E("big", "vel"), E("big", "var"), E("big", "ver"), E("big", "val")])

# ---------- Архитектура HDFS ----------
D["ch11-hdfs"] = dict(items=[
    N("client", "Клиент\nчитает или пишет\nфайл", 0, 300, "y", 240, 100),
    N("nn", "NameNode\nметаданные: имена файлов,\nгде лежат блоки", 520, 0, "g", 340, 110),
    Z("Стойка 1 (rack 1)", 380, 220, 560, 230),
    N("dn1", "DataNode 1\nблоки 1, 2", 420, 300, "p", 220, 100),
    N("dn2", "DataNode 2\nблоки 1, 3", 680, 300, "p", 220, 100),
    Z("Стойка 2 (rack 2)", 1180, 220, 560, 230),
    N("dn3", "DataNode 3\nблоки 2, 3", 1220, 300, "p", 220, 100),
    N("dn4", "DataNode 4\nблоки 1, 2", 1480, 300, "p", 220, 100),
    T("Каждый блок хранится в 3 копиях на разных узлах. NameNode не хранит данные, только карту блоков.", 0, 500, 20, GRAY),
], edges=[E("client", "nn", "где блоки?"), E("client", "dn1", "блоки"),
          E("dn2", "dn3", "репликация")])

# ---------- MapReduce: word count ----------
D["ch11-mapreduce"] = dict(items=[
    T("Вход", 0, -60, 22, GRAY), T("Map", 420, -60, 22, GRAY),
    T("Shuffle", 860, -60, 22, GRAY), T("Reduce", 1280, -60, 22, GRAY),
    N("i1", "Deer Bear River", 0, 60, "y", 280, 90),
    N("i2", "Car Car River", 0, 220, "y", 280, 90),
    N("i3", "Deer Car Bear", 0, 380, "y", 280, 90),
    N("m1", "Deer,1  Bear,1\nRiver,1", 420, 60, "p", 300, 90),
    N("m2", "Car,1  Car,1\nRiver,1", 420, 220, "p", 300, 90),
    N("m3", "Deer,1  Car,1\nBear,1", 420, 380, "p", 300, 90),
    N("s_bear", "Bear: 1, 1", 860, 0, "p", 260, 80),
    N("s_car", "Car: 1, 1, 1", 860, 140, "p", 260, 80),
    N("s_deer", "Deer: 1, 1", 860, 280, "p", 260, 80),
    N("s_river", "River: 1, 1", 860, 420, "p", 260, 80),
    N("r_bear", "Bear = 2", 1280, 0, "g", 220, 80),
    N("r_car", "Car = 3", 1280, 140, "g", 220, 80),
    N("r_deer", "Deer = 2", 1280, 280, "g", 220, 80),
    N("r_river", "River = 2", 1280, 420, "g", 220, 80),
], edges=[E("i1", "m1"), E("i2", "m2"), E("i3", "m3"),
          E("m1", "s_deer"), E("m1", "s_bear"), E("m1", "s_river"),
          E("m2", "s_car"), E("m2", "s_river"),
          E("m3", "s_deer"), E("m3", "s_car"), E("m3", "s_bear"),
          E("s_bear", "r_bear"), E("s_car", "r_car"), E("s_deer", "r_deer"), E("s_river", "r_river")])

# ---------- Архитектура Spark ----------
D["ch11-spark"] = dict(items=[
    N("driver", "Driver Program\nSparkContext, план\nвычислений (DAG)", 0, 0, "y", 320, 120),
    N("cm", "Cluster Manager\nYARN, Kubernetes\nили Standalone", 0, 320, "g", 320, 120),
    Z("Worker Node 1", 760, -30, 640, 230),
    N("ex1", "Executor 1\ncache + tasks", 800, 40, "p", 300, 100),
    Z("Worker Node 2", 760, 280, 640, 230),
    N("ex2", "Executor 2\ncache + tasks", 800, 350, "p", 300, 100),
    T("Driver раздаёт tasks всем executor. Executor держит данные в памяти (cache).", 0, 560, 20, GRAY),
], edges=[E("driver", "cm", "просит ресурсы"), E("cm", "ex1", "запускает"),
          E("cm", "ex2", "запускает"), E("driver", "ex1", "шлёт tasks")])

if __name__ == "__main__":
    run_all(D)
