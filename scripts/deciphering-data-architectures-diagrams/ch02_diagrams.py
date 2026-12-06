#!/usr/bin/env python3
"""Chapter 2 (types of data architectures) diagrams. Usage: ch02_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- main: six architectures by year (Table 2-1) ----------
D["ch02-architecture-map"] = dict(items=[
    Z("Централизованные: данными владеет IT", -25, -80, 1665, 230),
    N("rdw", "Реляционное\nхранилище (RDW)\n1984", 0, 0, "p", 260, 110),
    N("lake", "Data lake\n2010", 330, 0, "y", 260, 110),
    N("mdw", "Modern data\nwarehouse (MDW)\n2011", 660, 0, "g", 260, 110),
    N("fab", "Data fabric\n2016", 990, 0, "pu", 260, 110),
    N("lh", "Lakehouse\n2020", 1320, 0, "q", 260, 110),
    Z("Децентрализованная: владеют домены", 1295, 200, 310, 220),
    N("mesh", "Data mesh\n2019", 1320, 270, "r", 260, 110),
], edges=[E("rdw", "lake"), E("lake", "mdw"), E("mdw", "fab"), E("fab", "lh")])

# ---------- Fig 2-1, 2-2: warehouse vs lake ----------
D["ch02-warehouse-vs-lake"] = dict(items=[
    Z("Реляционное хранилище: schema on write", -25, -80, 1350, 250),
    N("oltp", "Рабочие системы\n(OLTP)", 0, 0, "p", 280, 130),
    N("rdw", "Реляционное хранилище\nвычисления и хранение\nсвязаны вместе", 420, 0, "g", 340, 130),
    N("rep", "Отчёты\nи запросы", 1000, 0, "y", 280, 130),
    Z("Data lake: schema on read", -25, 200, 1350, 250),
    N("src", "Источники: базы,\nдатчики, соцсети,\nфайлы", 0, 280, "p", 280, 130),
    N("lk", "Data lake\nобъектное хранилище,\nсырые файлы", 420, 280, "g", 340, 130),
    N("eng", "Отдельные\nвычислительные\nдвижки", 1000, 280, "y", 280, 130),
], edges=[E("oltp", "rdw", "копия"), E("rdw", "rep", "SQL"),
          E("src", "lk", "сырые"), E("lk", "eng", "схема\nпри чтении")])

# ---------- Fig 2-3: modern data warehouse ----------
D["ch02-modern-data-warehouse"] = dict(items=[
    Z("Modern data warehouse", 335, -80, 690, 460),
    N("src", "Источники\nданных", 0, 0, "p", 280, 130),
    N("lk", "Data lake\nприём и подготовка\nданных", 360, 0, "y", 280, 130),
    N("dw", "Реляционное хранилище\nвыдача, безопасность,\nсоответствие требованиям", 720, 0, "g", 280, 130),
    N("biz", "Бизнес-пользователи\nзапросы и отчёты", 1080, 0, "q", 280, 130),
    N("ds", "Data scientists\nмодели машинного\nобучения", 360, 220, "pu", 280, 130),
], edges=[E("src", "lk"), E("lk", "dw"), E("dw", "biz"), E("lk", "ds")])

# Fig 2-6 (centralized vs data mesh) is drawn once, in ch13_diagrams.py (ch13-central-vs-mesh).

if __name__ == "__main__":
    run_all(D)
