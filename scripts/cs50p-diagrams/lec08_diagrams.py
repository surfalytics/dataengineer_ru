#!/usr/bin/env python3
"""CS50P lecture 8 (OOP) diagrams. Usage: lec08_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main diagram, from a tuple to a class
D["lec08-map"] = dict(items=[
    T("Как хранить студента: от кортежа к классу", 0, -60, 22, "#1971c2"),
    N("t", "Кортеж\n(name, house)\nне меняется,\nнет имён", 0, 0, "n", 260, 130),
    N("l", "Список\n[name, house]\nменяется,\nнет имён", 350, 0, "n", 260, 130),
    N("d", "Словарь\n{name, house}\nесть имена,\nнет проверки", 700, 0, "y", 260, 130),
    N("c", "Класс Student\nданные + проверка\n+ действия", 1050, 0, "g", 280, 130),
    N("s1", "@property\nsetter", 300, 300, "p", 240, 100),
    N("s2", "@classmethod", 650, 300, "p", 240, 100),
    N("s3", "наследование", 1000, 300, "p", 240, 100),
    N("s4", "перегрузка\nоператоров", 1350, 300, "p", 240, 100),
], edges=[E("t", "l"), E("l", "d"), E("d", "c"),
          E("c", "s1"), E("c", "s2"), E("c", "s3"), E("c", "s4")])

# own: one class, many objects
D["lec08-class-objects"] = dict(items=[
    T("Один класс и объекты, созданные по нему", 0, -60, 22, "#1971c2"),
    N("cls", "class Student\n__init__(self, name, house)\n__str__(self)", 250, 0, "p", 420, 130),
    N("o1", "объект harry\nname = Harry\nhouse = Gryffindor", 0, 300, "g", 340, 130),
    N("o2", "объект draco\nname = Draco\nhouse = Slytherin", 580, 300, "g", 340, 130),
], edges=[E("cls", "o1", "Student(...)"), E("cls", "o2", "Student(...)")])

# own: property getter and setter
D["lec08-property"] = dict(items=[
    T("Свойство house: запись через setter, чтение через getter", 0, -310, 22, "#1971c2"),
    N("w", "student.house = x\n(запись)", 0, 0, "n", 280, 100),
    N("set", "setter\n@house.setter\nпроверяет x", 450, 0, "y", 280, 120),
    N("bad", "ValueError\nInvalid house", 450, -210, "r", 280, 90),
    N("store", "self._house\nздесь лежит\nзначение", 950, 125, "g", 280, 120),
    N("r", "print(student.house)\n(чтение)", 0, 250, "n", 280, 100),
    N("get", "getter\n@property\nвозвращает _house", 450, 250, "y", 280, 120),
], edges=[E("w", "set"), E("set", "bad", "плохое x"), E("set", "store", "хорошее x"),
          E("r", "get"), E("get", "store")])

# own: inheritance, our wizards and the exception tree
D["lec08-inheritance"] = dict(items=[
    Z("Наш пример: волшебники", -30, -100, 830, 560),
    Z("Исключения Python", 870, -100, 800, 760),
    N("w", "Wizard\nname", 270, 0, "p", 260, 110),
    N("s", "Student\nname + house", 0, 280, "g", 260, 110),
    N("p", "Professor\nname + subject", 520, 280, "g", 280, 110),
    N("b", "BaseException", 1250, 0, "n", 280, 90),
    N("e", "Exception", 1250, 170, "n", 280, 90),
    N("v", "ValueError", 950, 340, "y", 260, 90),
    N("lk", "LookupError", 1330, 340, "n", 260, 90),
    N("k", "KeyError", 1330, 510, "y", 260, 90),
], edges=[E("s", "w", "наследует"), E("p", "w", "наследует"),
          E("e", "b"), E("v", "e"), E("lk", "e"), E("k", "lk")])

if __name__ == "__main__":
    run_all(D)
