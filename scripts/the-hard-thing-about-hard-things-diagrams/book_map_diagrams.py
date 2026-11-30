#!/usr/bin/env python3
"""Book map of The Hard Thing About Hard Things for the overview page. Usage: book_map_diagrams.py"""
from excb import N, E, T, run_all

D = {}

# Три блока: история (1-3), уроки (4-8), итог (9). Змейка в три строки.
D["book-map"] = dict(items=[
    T("The Hard Thing About Hard Things: карта книги", 0, -60, 24, "#495057"),
    N("a", "История\nглавы 1-3\nNetscape, Loudcloud, Opsware,\nпродажа HP за $1,65 млрд", 0, 0, "p", 380, 140),
    N("b", "Кризис\nглава 4\nthe Struggle, правда,\nсокращения, увольнения", 540, 0, "r", 380, 140),
    N("c", "Люди\nглава 5\nобучение, найм руководителей,\nmanagement debt", 1080, 0, "g", 380, 140),
    N("d", "Рост компании\nглава 6\nполитика, титулы, 1:1,\nкультура, оргструктура", 1080, 260, "y", 380, 140),
    N("e", "Лидерство\nглава 7\nпсихология CEO, peacetime\nи wartime, оценка CEO", 540, 260, "q", 380, 140),
    N("f", "Правил нет\nглава 8\nответственность, сильная\nкоманда, продавать ли", 0, 260, "pu", 380, 140),
    N("g", "Итог\nглава 9\nAndreessen Horowitz\nи урок: прими the Struggle", 0, 520, "n", 380, 140),
], edges=[E("a", "b"), E("b", "c"), E("c", "d"), E("d", "e"), E("e", "f"), E("f", "g")])

if __name__ == "__main__":
    run_all(D)
