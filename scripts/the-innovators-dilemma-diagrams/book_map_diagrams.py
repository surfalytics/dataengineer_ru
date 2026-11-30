#!/usr/bin/env python3
"""Book map of The Innovator's Dilemma for the overview page. Usage: book_map_diagrams.py"""
from excb import N, E, T, run_all

D = {}

D["book-map"] = dict(items=[
    T("The Innovator's Dilemma: карта книги", 0, -60, 24, "#495057"),
    N("a", "Введение\nзагадка: хорошие компании\nпроигрывают, делая всё правильно", 0, 0, "p", 360, 130),
    N("b", "Часть 1. Почему лидеры проигрывают\nглавы 1-4\nдиски, экскаваторы, сталь,\nvalue network", 520, 0, "r", 380, 130),
    N("c", "Часть 2. Как управлять disruption\nглавы 5-9\nпять принципов: клиенты, размер,\nновые рынки, RPV, oversupply", 1060, 0, "y", 380, 130),
    N("d", "Кейс\nглава 10\nпринципы на примере\nэлектромобиля", 1060, 240, "g", 380, 130),
    N("e", "Итоги\nглава 11\nсемь выводов и выход\nдля лидеров", 520, 240, "q", 380, 130),
], edges=[E("a", "b"), E("b", "c"), E("c", "d"), E("d", "e")])

if __name__ == "__main__":
    run_all(D)
