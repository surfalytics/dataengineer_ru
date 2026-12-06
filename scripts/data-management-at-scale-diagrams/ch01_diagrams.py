#!/usr/bin/env python3
"""Chapter 1 (the journey to becoming data-driven) diagrams. Usage: ch01_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- main: six trends push data management to decentralization ----------
D["ch01-trends"] = dict(items=[
    N("t1", "Аналитика:\nкаждому случаю\nсвои данные", 0, 0, "p", 220, 110),
    N("t2", "Быстрая разработка:\nDevOps и\nмикросервисы", 260, 0, "p", 220, 110),
    N("t3", "Облако: данные\nидут к вычислениям", 520, 0, "p", 220, 110),
    N("t4", "Приватность и\nрегуляторы", 780, 0, "p", 220, 110),
    N("t5", "Операционные и\nаналитические\nсистемы сближаются", 1040, 0, "p", 220, 110),
    N("t6", "Экосистемы:\nданные идут к\nпартнёрам", 1300, 0, "p", 220, 110),
    N("res", "Данные неизбежно распределяются:\nдецентрализация — будущее data management", 410, 250, "y", 700, 100),
    N("str", "Нужна data strategy: общие стандарты\nи федеративные обязанности", 410, 430, "g", 700, 90),
], edges=[E("t1", "res"), E("t2", "res"), E("t3", "res"), E("t4", "res"), E("t5", "res"), E("t6", "res"),
          E("res", "str")])

# ---------- Figure 1-1: DAMA-DMBOK, 11 areas and where the book covers them ----------
D["ch01-dama-map"] = dict(items=[
    N("gov", "Data governance (глава 8)\nв центре всех областей", 330, 0, "pu", 440, 90),
    N("a1", "Data architecture\nглавы 2 и 3", 0, 170, "p", 260, 80),
    N("a2", "Data modeling and design\nглавы 4, 7 и 11", 300, 170, "p", 260, 80),
    N("a3", "Data storage and operations\nглава 11", 600, 170, "p", 260, 80),
    N("a4", "Data security\nглава 8", 900, 170, "p", 260, 80),
    N("a5", "Data integration and\ninteroperability: главы 4, 5, 6", 1200, 170, "g", 300, 80),
    N("b1", "Document and content\nmanagement: главы 5 и 6", 0, 290, "p", 260, 80),
    N("b2", "Reference and master data\nmanagement: глава 10", 300, 290, "p", 260, 80),
    N("b3", "Data warehousing and BI\nглава 11", 600, 290, "p", 260, 80),
    N("b4", "Metadata management\nглава 9", 900, 290, "g", 260, 80),
    N("b5", "Data quality management\nглавы 2 и 3", 1200, 290, "p", 300, 80),
    T("Зелёным выделены области, которые автор считает недоописанными в DAMA-DMBOK", 120, 410, 18, "#2f9e44"),
], edges=[])

# ---------- Figure 1-2: the central team is the bottleneck ----------
D["ch01-central-bottleneck"] = dict(items=[
    N("apps", "Команды приложений:\nисточники данных", 0, 0, "p", 300, 100),
    N("core", "Одна центральная команда:\nодин ETL, одна модель,\nодна платформа", 480, 0, "y", 340, 110),
    N("dw", "Корпоративный data warehouse\nили data lake", 1000, 0, "pu", 340, 100),
    N("use", "Потребители:\nотчёты, ML, приложения", 480, 230, "g", 340, 100),
    N("q", "Очередь заявок и тикетов:\nкаждая команда ждёт другую", 480, 400, "r", 340, 90),
], edges=[E("apps", "core", "данные"), E("core", "dw", "загрузка"),
          E("dw", "use", dashed=True), E("use", "q", dashed=True)])

# ---------- data warehouse vs data lake: why both fail at scale ----------
D["ch01-dwh-vs-lake"] = dict(items=[
    N("h1", "Enterprise data warehouse:\nодна «правда» для всех", 0, 0, "p", 500, 90),
    N("a1", "Годы на унификацию, смысл\nданных в доменах разный", 0, 150, "y", 500, 90),
    N("a2", "Сильная связанность:\n«big ball of mud»", 0, 290, "y", 500, 90),
    N("a3", "Нет владельца качества,\nпостоянные заплатки", 0, 430, "y", 500, 90),
    N("h2", "Data lake: сырые данные\nкак есть, schema-on-read", 640, 0, "pu", 500, 90),
    N("b1", "Десятки тысяч таблиц,\nнепонятные структуры", 640, 150, "y", 500, 90),
    N("b2", "Пайплайны ломаются, когда\nисточник меняет схему", 640, 290, "y", 500, 90),
    N("b3", "Одна общая платформа\nтрудно поддерживается", 640, 430, "y", 500, 90),
    T("Общее: централизованное мышление и одна команда как узкое место", 230, 570, 20, "#e03131"),
], edges=[E("h1", "a1"), E("a1", "a2"), E("a2", "a3"),
          E("h2", "b1"), E("b1", "b2"), E("b2", "b3")])

if __name__ == "__main__":
    run_all(D)
