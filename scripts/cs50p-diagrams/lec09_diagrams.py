#!/usr/bin/env python3
"""CS50P lecture 9 (Et Cetera) diagrams. Usage: lec09_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main diagram, the map of the lecture in five groups
D["lec09-map"] = dict(items=[
    T("Карта лекции: инструменты Python сверх основ", 0, -60, 22, "#1971c2"),
    N("root", "Остальное в Python", 670, 0, "p", 320, 90),
    N("g1", "Состояние программы\nset\nglobal и класс\nконстанты", 0, 220, "y", 300, 170),
    N("g2", "Надёжность\nаннотации типов и mypy\nстроки документации", 340, 220, "g", 300, 170),
    N("g3", "Вызов функций\nargparse\nраспаковка * и **\n*args и **kwargs", 680, 220, "pu", 300, 170),
    N("g4", "Последовательности\nmap и filter\nlist и dictionary\ncomprehension\nenumerate", 1020, 220, "q", 300, 170),
    N("g5", "Большие данные\nгенераторы\nyield", 1360, 220, "db", 300, 170),
], edges=[E("root", "g1"), E("root", "g2"), E("root", "g3"), E("root", "g4"), E("root", "g5")])

# own: three ways to change the balance
D["lec09-global"] = dict(items=[
    T("Как менять баланс: три способа", 0, -60, 22, "#1971c2"),
    N("a", "Без global\nbalance += n\nвнутри функции", 0, 0, "r", 380, 130),
    N("a2", "UnboundLocalError\nbalance стала локальной\nи ещё не имеет значения", 0, 240, "r", 380, 130),
    N("b", "С global\nglobal balance\nbalance += n", 480, 0, "y", 380, 130),
    N("b2", "Работает\nменяем переменную модуля", 480, 240, "g", 380, 130),
    N("c", "Класс Account\nself._balance += n", 960, 0, "p", 380, 130),
    N("c2", "Работает\nсостояние хранит объект,\nснаружи только @property", 960, 240, "g", 380, 130),
], edges=[E("a", "a2"), E("b", "b2"), E("c", "c2")])

# own: * and ** at a call
D["lec09-unpack"] = dict(items=[
    T("Распаковка при вызове: * по позициям, ** по именам", 0, -60, 22, "#1971c2"),
    N("lst", "Список\n[\"db.local\", 5432, \"etl\"]", 0, 0, "p", 380, 110),
    N("call", "connection_string(\nhost, port, user)", 640, 0, "y", 380, 110),
    N("dct", "Словарь\n{\"host\": ..., \"port\": ...,\n\"user\": ...}", 1280, 0, "g", 380, 110),
    N("res", "etl@db.local:5432", 640, 240, "n", 380, 90),
    N("n1", "Первый элемент идёт в host,\nвторой в port, третий в user", 0, 240, "n", 380, 110),
    N("n2", "Ключи словаря должны\nсовпадать с именами\nпараметров", 1280, 240, "n", 380, 110),
], edges=[E("lst", "call", "*"), E("dct", "call", "**"), E("call", "res"),
          E("lst", "n1", dashed=True), E("dct", "n2", dashed=True)])

# own: one task, three notations
D["lec09-comprehension"] = dict(items=[
    T("Одна задача, три записи: оплаченные заказы", 0, -60, 22, "#1971c2"),
    N("src", "orders\nсписок словарей\nstatus: paid или new", 0, 150, "n", 340, 130),
    N("m1", "Цикл\nfor, if, append\n4 строки", 560, 0, "y", 360, 110),
    N("m2", "filter(lambda o: ..., orders)\nфункция-вопрос\nи данные", 560, 170, "p", 360, 110),
    N("m3", "[o[\"id\"] for o in orders\nif o[\"status\"] == \"paid\"]\nодна строка", 560, 340, "g", 360, 110),
    N("dst", "[1, 3, 4]\nid оплаченных заказов", 1140, 150, "g", 340, 130),
], edges=[E("src", "m1"), E("src", "m2"), E("src", "m3"),
          E("m1", "dst"), E("m2", "dst"), E("m3", "dst")])

# own: list builds everything first, generator yields one value per request
D["lec09-generator"] = dict(items=[
    T("Список строит всё сразу, генератор отдаёт по одному значению", 0, -60, 22, "#1971c2"),
    Z("Список: return flock", -30, -10, 1330, 200),
    N("l1", "sheep_list(n)\nсобирает все n строк", 0, 50, "y", 360, 110),
    N("l2", "flock\nвсе строки в памяти", 480, 50, "r", 360, 110),
    N("l3", "for печатает\nстроки одну за другой", 960, 50, "p", 340, 110),
    Z("Генератор: yield", -30, 260, 1690, 200),
    N("g1", "for просит\nследующее значение", 0, 320, "p", 340, 110),
    N("g2", "sheep_gen\nсчитает одну строку", 480, 320, "y", 340, 110),
    N("g3", "yield\nотдаёт строку\nи засыпает", 960, 320, "g", 300, 110),
    N("g4", "print\nвыводит строку", 1400, 320, "n", 230, 110),
], edges=[E("l1", "l2"), E("l2", "l3"),
          E("g1", "g2"), E("g2", "g3"), E("g3", "g4")])

if __name__ == "__main__":
    run_all(D)
