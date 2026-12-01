#!/usr/bin/env python3
"""CS50P lecture 6 (File I/O) diagrams. Usage: lec06_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main diagram, from a text file to a sorted list of dictionaries and back to a file
D["lec06-map"] = dict(items=[
    T("Путь данных: файл → программа → файл", 0, -60, 22, "#1971c2"),
    N("a", "names.txt\nодно имя в строке", 0, 0, "n", 280, 110),
    N("b", "students.csv\nколонки через запятую", 420, 0, "y", 280, 110),
    N("c", "csv.DictReader\nстрока файла → словарь", 840, 0, "p", 280, 110),
    N("d", "список словарей\nв памяти", 1260, 0, "g", 280, 110),
    N("e", "sorted(..., key=...)\nпорядок по нужному полю", 1260, 240, "q", 280, 110),
    N("f", "печать\nна экран", 840, 240, "n", 280, 110),
    N("g", "csv.DictWriter\nсловари → строки файла", 1260, 480, "p", 280, 110),
    N("h", "новый файл\nstudents.csv", 840, 480, "y", 280, 110),
], edges=[E("a", "b"), E("b", "c"), E("c", "d"), E("d", "e"), E("e", "f"), E("e", "g"), E("g", "h")])

# own: the with statement closes the file on every way out of the block
D["lec06-with"] = dict(items=[
    T("with open(...) as file: файл закрывается сам", 0, -60, 22, "#1971c2"),
    N("a", "open(\"names.txt\", \"a\")\nоткрыли файл", 0, 0, "p", 300, 110),
    N("b", "блок with\nfile.write(...)", 450, 0, "g", 300, 110),
    N("c", "выход из блока\nфайл закрыт", 900, 0, "g", 300, 110),
    N("d", "ошибка внутри блока\nфайл всё равно закроется", 900, 230, "r", 300, 110),
    N("e", "без with: забыли\nclose() — риск потерять данные", 450, 230, "y", 300, 110),
], edges=[E("a", "b"), E("b", "c"), E("b", "d", dashed=True), E("d", "c", dashed=True), E("e", "b", dashed=True)])

# own: DictReader turns CSV lines into dictionaries by the header row
D["lec06-csv-dicts"] = dict(items=[
    T("csv.DictReader: заголовок задаёт ключи словаря", 0, -60, 22, "#1971c2"),
    N("f", "students.csv\nname,home\nHarry,\"Number Four, Privet Drive\"\nRon,The Burrow\nDraco,Malfoy Manor", 0, 0, "y", 420, 190),
    N("r", "csv.DictReader\nпервая строка — ключи,\nкаждая следующая — словарь", 560, 40, "p", 320, 110),
    N("d1", "{name: Harry,\n home: Number Four, Privet Drive}", 1020, -30, "g", 420, 90),
    N("d2", "{name: Ron, home: The Burrow}", 1020, 90, "g", 420, 90),
    N("d3", "{name: Draco, home: Malfoy Manor}", 1020, 210, "g", 420, 90),
], edges=[E("f", "r"), E("r", "d1"), E("r", "d2"), E("r", "d3")])

# own: sorted calls the key function for every element
D["lec06-sort-key"] = dict(items=[
    T("sorted(students, key=...): функцию key вызывает сам sorted", 0, -60, 22, "#1971c2"),
    N("s1", "{name: Hermione, house: Gryffindor}", 0, 0, "p", 380, 90),
    N("s2", "{name: Draco, house: Slytherin}", 0, 130, "p", 380, 90),
    N("s3", "{name: Harry, house: Gryffindor}", 0, 260, "p", 380, 90),
    N("fn", "key = lambda s: s[\"name\"]\nвызывается для каждого словаря", 520, 90, "q", 340, 170),
    N("k1", "Hermione", 1000, 0, "y", 200, 90),
    N("k2", "Draco", 1000, 130, "y", 200, 90),
    N("k3", "Harry", 1000, 260, "y", 200, 90),
    N("res", "порядок:\nDraco, Harry,\nHermione", 1340, 90, "g", 260, 170),
], edges=[E("s1", "fn"), E("s2", "fn"), E("s3", "fn"), E("fn", "k1"), E("fn", "k2"), E("fn", "k3"),
          E("k1", "res"), E("k2", "res"), E("k3", "res")])

if __name__ == "__main__":
    run_all(D)
