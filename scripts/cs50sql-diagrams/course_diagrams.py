#!/usr/bin/env python3
"""CS50 SQL course overview diagram. Usage: course_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: the map of the course. Row 1: read data (0-1), build the schema (2-3).
# Row 2, right to left: work with saved queries and speed (4-5), grow (6).
D["course-map"] = dict(items=[
    T("Карта курса CS50 SQL: от первого запроса к базе на нескольких серверах", 0, -60, 22, "#1971c2"),
    Z("Читать данные", -30, -10, 660, 190),
    N("l0", "0. Запросы\nSELECT, WHERE,\nORDER BY", 0, 40, "p", 280, 120),
    N("l1", "1. Связи между\nтаблицами\nключи, JOIN", 320, 40, "p", 280, 120),
    Z("Строить базу и менять данные", 700, -10, 660, 190),
    N("l2", "2. Проектирование\nсхемы\nнормализация, типы", 730, 40, "g", 280, 120),
    N("l3", "3. Запись данных\nINSERT, UPDATE,\nDELETE", 1050, 40, "g", 280, 120),
    Z("Удобно и быстро", 700, 260, 660, 190),
    N("l4", "4. Представления\nи CTE", 1050, 310, "y", 280, 120),
    N("l5", "5. Оптимизация\nиндексы,\nтранзакции", 730, 310, "y", 280, 120),
    Z("Расти", 290, 260, 340, 190),
    N("l6", "6. Масштабирование\nMySQL, PostgreSQL,\nрепликация", 320, 310, "q", 280, 120),
], edges=[E("l0", "l1"), E("l1", "l2"), E("l2", "l3"), E("l3", "l4"), E("l4", "l5"), E("l5", "l6")])

if __name__ == "__main__":
    run_all(D)
