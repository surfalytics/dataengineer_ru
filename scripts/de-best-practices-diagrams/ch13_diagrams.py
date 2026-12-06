#!/usr/bin/env python3
"""Chapter 13 (profiling, gaps, calendars, metadata) diagrams. Usage: ch13_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main map of the chapter: raw data -> profiling -> metadata -> data product
D["ch13-niche-areas"] = dict(items=[
    N("raw", "Сырые данные\nс пропусками,\nповторами, шумом", 0, 120, "n", 240, 120),
    Z("Профилирование (wrangling): данные приводят в нужный вид", 330, 0, 640, 520),
    N("gap", "Пропуски и\nповторы (overstatement)", 360, 60, "p", 270, 100),
    N("trend", "Тренды и\nотклонения от них", 670, 60, "p", 270, 100),
    N("cal", "Календари данных\nи событий", 360, 200, "p", 270, 100),
    N("rest", "restatement и\ncorrection", 670, 200, "p", 270, 100),
    N("anom", "Обнаружение аномалий:\nправила + ML + суждения людей", 360, 340, "pu", 580, 110),
    Z("Метаданные: сохраняют смысл", 1060, 0, 380, 520),
    N("desc", "Описательные", 1090, 60, "db", 320, 80),
    N("lin", "Администрирования\nи lineage", 1090, 190, "db", 320, 100),
    N("sem", "Структурные\nи семантические", 1090, 340, "db", 320, 100),
    N("prod", "Готовый data product:\nчистый, понятный,\nс контекстом", 560, 600, "g", 440, 120),
], edges=[E("raw", "gap"), E("anom", "prod"), E("lin", "prod"), E("sem", "prod")])

# Fig 13.1 (idea): swimlane around the trend mean, buckets std1/std2/std3
D["ch13-swimlane"] = dict(items=[
    Z("std3: сильное отклонение, вероятная аномалия", 0, 0, 1100, 120),
    Z("std2: заметное отклонение, нужна проверка", 0, 150, 1100, 120),
    Z("std1: норма, значение в коридоре тренда", 0, 300, 1100, 120),
    Z("std2: заметное отклонение, нужна проверка", 0, 450, 1100, 120),
    Z("std3: сильное отклонение, вероятная аномалия", 0, 600, 1100, 120),
    N("p1", "точка 1", 250, 340, "g", 120, 50),
    N("p2", "точка 2", 480, 360, "g", 120, 50),
    N("p3", "точка 3", 710, 190, "y", 120, 50),
    N("p4", "точка 4", 940, 640, "r", 120, 50),
    T("Центральная линия — среднее тренда; коридор строят вокруг неё", 0, 740, 20, "#495057"),
], edges=[E("p1", "p2", head=False), E("p2", "p3", head=False, dashed=True), E("p3", "p4", head=False, dashed=True)])

# own: stacked data point (raw value + correction layers = effective value)
D["ch13-stacked-point"] = dict(items=[
    N("raw", "Сырое значение\n(не меняется никогда)", 0, 200, "n", 280, 110),
    N("l1", "Слой 1: заполнение\nпропуска (синтетика)", 380, 0, "p", 300, 100),
    N("l2", "Слой 2: поправка на\nповтор (overstatement)", 380, 160, "p", 300, 100),
    N("l3", "Слой 3: календарная\nлинза (високосный год)", 380, 320, "p", 300, 100),
    N("l4", "Слой N: новый слой\nпосле обновления модели", 380, 480, "pu", 300, 100),
    N("eff", "stacked data point:\nэффективное значение\n= сырое + все слои", 800, 200, "g", 300, 120),
    N("meta", "Хранилище метаданных:\nвсе слои для lineage,\nаудита и отката", 800, 420, "db", 300, 120),
    N("use", "Аналитик, ML\nи отчёты", 1200, 215, "y", 220, 90),
], edges=[E("raw", "l1"), E("raw", "l2"), E("raw", "l3"), E("raw", "l4"),
          E("l1", "eff"), E("l2", "eff"), E("l3", "eff"), E("l4", "meta", dashed=True),
          E("eff", "use"), E("eff", "meta", dashed=True)])

# Fig 13.2 / 13.3 (idea): semantic layer between sources and consumers
D["ch13-semantic-layer"] = dict(items=[
    N("s1", "Хранилище данных", 0, 0, "db", 260, 80),
    N("s2", "data lake /\nlakehouse", 0, 130, "db", 260, 90),
    N("s3", "Облачные\nсервисы", 0, 270, "db", 260, 80),
    Z("semantic layer", 380, -40, 520, 450),
    N("gov", "Управление:\nдоступ, определения\nметрик, lineage", 410, 20, "p", 460, 100),
    N("qe", "Query engine:\nодин интерфейс\nдля всех клиентов", 410, 170, "pu", 460, 100),
    N("perf", "Скорость:\nагрегаты и кэш", 410, 310, "p", 460, 70),
    N("c1", "BI: SQL (ODBC/JDBC)\nили MDX/DAX (XMLA)", 1010, 0, "g", 330, 90),
    N("c2", "ML и data scientist:\nPython", 1010, 140, "g", 330, 90),
    N("c3", "Свои приложения:\nREST", 1010, 280, "g", 330, 90),
], edges=[E("s1", "gov"), E("s2", "qe"), E("s3", "perf"),
          E("qe", "c1"), E("qe", "c2"), E("qe", "c3")])

if __name__ == "__main__":
    run_all(D)
