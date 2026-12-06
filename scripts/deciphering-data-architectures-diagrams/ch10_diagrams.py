#!/usr/bin/env python3
"""Chapter 10 (Modern data warehouse) diagrams. Usage: ch10_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"

# ---------- Fig 10-1: MDW = RDW + data lake, four kinds of analytics ----------
D["ch10-hybrid"] = dict(items=[
    N("mdw", "Modern data warehouse\n(MDW) = RDW + data lake", 300, 0, "y", 360, 100),
    N("rdw", "Реляционное хранилище (RDW)\nсверху вниз\nschema on write", 0, 210, "p", 340, 110),
    N("lake", "data lake\nснизу вверх\nschema on read", 640, 210, "g", 340, 110),
    N("desc", "Descriptive\nчто произошло", 0, 400, "q", 340, 90),
    N("diag", "Diagnostic\nпочему произошло", 0, 560, "q", 340, 90),
    N("pred", "Predictive\nчто будет", 640, 400, "pu", 340, 90),
    N("pres", "Prescriptive\nчто сделать, чтобы\nполучить нужный результат", 640, 560, "pu", 340, 100),
], edges=[
    E("mdw", "rdw"), E("mdw", "lake"),
    E("lake", "rdw", "копия данных"),
    E("rdw", "desc"), E("desc", "diag"),
    E("lake", "pred"), E("pred", "pres"),
])

# ---------- Fig 10-2: five stages of data journey ----------
D["ch10-journey"] = dict(items=[
    Z("2. Storage: data lake", 280, -30, 960, 190),
    N("src", "1. Ingestion\nисточники:\non-prem и облако,\nbatch и real-time", 0, 10, "y", 220, 120),
    N("raw", "raw layer", 310, 30, "p", 170, 80),
    N("conf", "conformed layer\n(Parquet)", 520, 30, "p", 170, 80),
    N("clean", "cleansed layer", 730, 30, "p", 170, 80),
    N("pres", "presentation\nlayer", 940, 30, "p", 170, 80),
    N("rdw", "4. Data modeling\nRDW: 3NF и\nstar schema", 1320, 10, "g", 220, 120),
    N("bi", "5. Visualization\nотчёты и\ndashboards", 1620, 10, "g", 200, 120),
    N("comp", "3. Transformation\nвычисления отдельно\nот хранения", 520, 260, "pu", 380, 100),
    N("ds", "Data scientists:\nraw, cleansed, presentation,\nsandbox, RDW", 0, 260, "q", 340, 100),
], edges=[
    E("src", "raw"), E("raw", "conf"), E("conf", "clean"), E("clean", "pres"),
    E("pres", "rdw"), E("rdw", "bi"),
    E("comp", "clean", dashed=True),
    E("ds", "raw", dashed=True),
])

# ---------- Fig 10-3..10-5: three stepping stones ----------
D["ch10-stepping-stones"] = dict(items=[
    Z("EDW augmentation", -20, -20, 500, 600),
    N("a_src", "Источники", 130, 50, "y", 220, 70),
    N("a_edw", "EDW\n(основные данные)", 0, 210, "p", 220, 90),
    N("a_lake", "data lake\n(только big data)", 260, 210, "g", 220, 90),
    N("a_bi", "Отчёты", 130, 400, "q", 220, 70),
    T("Основные данные остаются в EDW", 20, 510, 16, GRAY),
    Z("Temporary data lake + EDW", 540, -20, 500, 600),
    N("b_src", "Источники", 690, 50, "y", 220, 70),
    N("b_lake", "data lake\n(временная подготовка)", 670, 190, "g", 260, 80),
    N("b_edw", "EDW", 690, 330, "p", 220, 70),
    N("b_bi", "Отчёты", 690, 460, "q", 220, 70),
    Z("All-in-one", 1100, -20, 500, 600),
    N("c_src", "Источники", 1250, 50, "y", 220, 70),
    N("c_lake", "data lake\n(всё хранение и запросы)", 1230, 210, "g", 260, 90),
    N("c_bi", "Отчёты", 1250, 400, "q", 220, 70),
    T("Нет RDW: нужно добавить его", 1180, 510, 16, GRAY),
], edges=[
    E("a_src", "a_edw"), E("a_src", "a_lake"), E("a_edw", "a_bi"), E("a_lake", "a_bi"),
    E("b_src", "b_lake"), E("b_lake", "b_edw"), E("b_edw", "b_bi"),
    E("c_src", "c_lake"), E("c_lake", "c_bi"),
])

if __name__ == "__main__":
    run_all(D)
