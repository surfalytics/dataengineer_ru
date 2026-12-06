#!/usr/bin/env python3
"""Chapter 12 (data lakehouse) diagrams. Usage: ch12_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 12-2: lakehouse architecture, five stages, one repository
D["ch12-architecture"] = dict(items=[
    T("Lakehouse: пять этапов и одна копия данных", 0, -50, 22, "#1971c2"),
    N("s0", "Источники\nданных", 0, 0, "n", 190, 110),
    N("s1", "1. Ingestion\nпоступление\nданных", 230, 0, "p", 190, 110),
    N("s2", "2. Storage\ndata lake\nв формате Delta", 460, 0, "db", 190, 110),
    N("s3", "3. Transformation\nочистка и\nобработка", 690, 0, "pu", 190, 110),
    N("s4", "4. Modeling\nrelational\nserving layer", 920, 0, "y", 190, 110),
    N("s5", "5. Visualization\nотчёты и\nдашборды", 1150, 0, "g", 190, 110),
    T("Нет второго хранилища: данные не копируют из озера в RDW", 230, 170, 18, "#2f9e44"),
], edges=[E("s0", "s1"), E("s1", "s2"), E("s2", "s3"), E("s3", "s4"), E("s4", "s5")])

# own (book text): how UPDATE works in a Delta table
D["ch12-delta-update"] = dict(items=[
    T("Как Delta Lake выполняет UPDATE", 0, -50, 22, "#1971c2"),
    N("u1", "Delta Table:\nфайлы Parquet A, B, C\nи transaction log", 0, 0, "db", 270, 110),
    N("u2", "UPDATE с условием:\nнайти файлы с нужными\nстроками (файл B)", 310, 0, "p", 270, 110),
    N("u3", "Прочитать файл B\nв память и изменить\nстроки", 620, 0, "pu", 270, 110),
    N("u6", "Файлы A и C не тронуты,\nстарая версия остаётся\nдля time travel", 0, 220, "g", 270, 110),
    N("u5", "В transaction log:\nдобавить B', убрать B", 310, 220, "y", 270, 110),
    N("u4", "Записать новый\nфайл B'", 620, 220, "pu", 270, 110),
], edges=[E("u1", "u2"), E("u2", "u3"), E("u3", "u4"), E("u4", "u5"), E("u5", "u6")])

# own (book text): relational serving layer
D["ch12-serving-layer"] = dict(items=[
    T("Relational serving layer связывает файлы озера", 0, -50, 22, "#1971c2"),
    N("f1", "Файл orders\nв Delta Lake\n(без связей)", 0, 0, "db", 250, 110),
    N("f2", "Файл customers\nв Delta Lake\n(без связей)", 0, 160, "db", 250, 110),
    N("v1", "Relational serving layer:\nSQL view, join,\nсвязи и метаданные", 330, 80, "y", 270, 110),
    N("r1", "Отчёт или дашборд:\nпользователь думает,\nчто читает RDW", 680, 80, "g", 270, 110),
    T("Без слоя метаданные не привязаны к данным", 0, 310, 18, "#c92a2a"),
], edges=[E("f1", "v1"), E("f2", "v1"), E("v1", "r1")])

# own (book text): what to do when a trade-off hurts
D["ch12-tradeoffs"] = dict(items=[
    T("Что делать, если компромисс lakehouse мешает", 0, -50, 22, "#1971c2"),
    N("c0", "Lakehouse:\nодна копия данных\nбез RDW", 0, 160, "db", 250, 110),
    N("o1", "Запросы за ~5 секунд\nустраивают: ничего\nне менять", 340, 0, "g", 320, 110),
    N("o2", "Дашборду нужны\nмиллисекунды: скопировать\nнужные данные в RDW", 340, 160, "y", 320, 110),
    N("o3", "Не хватает безопасности\nили конкурентности:\nRDW для этих данных", 340, 320, "y", 320, 110),
    N("o4", "Не копировать всё:\nтолько проблемные\nнаборы данных", 740, 240, "n", 270, 110),
], edges=[E("c0", "o1"), E("c0", "o2"), E("c0", "o3"), E("o2", "o4"), E("o3", "o4")])

if __name__ == "__main__":
    run_all(D)
