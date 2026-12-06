#!/usr/bin/env python3
"""Глава 2 (Apache Iceberg и lakehouse). Usage: ch02_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 2.1 + 2.3: слои метаданных Iceberg, путь чтения и записи (главная диаграмма)
D["ch02-metadata-layers"] = dict(items=[
    Z("Метаданные", -30, 290, 380, 540),
    N("eng", "Движок запросов\n(Spark, Trino, Dremio...)", 0, 0, "n", 320, 90),
    N("cat", "Каталог\nсписок таблиц и ссылок\nна текущий файл метаданных", 0, 160, "pu", 320, 110),
    N("meta", "metadata.json\nсхема, partition spec,\nсписок snapshot", 0, 340, "p", 320, 110),
    N("ml", "Список манифестов\nодин snapshot,\nссылки на манифесты", 0, 520, "p", 320, 110),
    N("man", "Файлы манифестов\nфайлы данных и\nстатистика столбцов", 0, 700, "p", 320, 110),
    N("data", "Файлы данных\n(Parquet)", 0, 880, "db", 320, 90),
    T("Чтение: сверху вниз", 400, 420, 20),
    T("Запись: файлы данных, затем\nметаданные, затем каталог", 400, 520, 20),
], edges=[E("eng", "cat"), E("cat", "meta"), E("meta", "ml"), E("ml", "man"), E("man", "data")])

# Fig 2.4: отсечение файлов по статистике столбца
D["ch02-pruning"] = dict(items=[
    N("q", "Запрос:\nWHERE total > 100", 0, 0, "y", 360, 90),
    N("st", "Статистика в манифесте\n(диапазон total по файлам)", 460, 0, "pu", 360, 90),
    N("f1", "001.parquet\ntotal 30,00-65,56\nпропускаем", 0, 200, "r", 260, 110),
    N("f2", "002.parquet\ntotal 70,00-120,56\nчитаем", 300, 200, "g", 260, 110),
    N("f3", "003.parquet\ntotal 150,00-180,00\nчитаем", 600, 200, "g", 260, 110),
], edges=[E("q", "st"), E("st", "f1", "max < 100"), E("st", "f2"), E("st", "f3")])

# Fig 2.5: time travel, snapshot -> список файлов
D["ch02-time-travel"] = dict(items=[
    Z("Файлы", -30, 290, 320, 340), Z("Файлы", 370, 290, 320, 340),
    N("q", "SELECT ... AT SNAPSHOT 1", 0, 0, "y", 360, 80),
    N("s1", "Snapshot 1", 0, 190, "p", 260, 80),
    N("s2", "Snapshot 2", 400, 190, "p", 260, 80),
    N("a1", "001.parquet", 0, 320, "db", 260, 70), N("a2", "002.parquet", 0, 420, "db", 260, 70), N("a3", "003.parquet", 0, 520, "db", 260, 70),
    N("b2", "002.parquet", 400, 320, "db", 260, 70), N("b3", "003.parquet", 400, 420, "db", 260, 70), N("b4", "004.parquet", 400, 520, "g", 260, 70),
], edges=[E("q", "s1", "читаем"), E("s1", "a1"), E("a1", "a2", head=False), E("a2", "a3", head=False),
          E("s2", "b2"), E("b2", "b3", head=False), E("b3", "b4", head=False)])

# Fig 2.6: пять слоёв lakehouse
D["ch02-five-layers"] = dict(items=[
    N("l5", "Слой потребления\nBI, AI и ML, приложения", 0, 0, "g", 420, 90),
    N("l4", "Слой federation\nsemantic layer, федеративные запросы", 0, 130, "pu", 420, 90),
    N("l3", "Слой каталога\nединый источник правды о таблицах", 0, 260, "p", 420, 90),
    N("l2", "Слой ingestion\nbatch и streaming в таблицы Iceberg", 0, 390, "y", 420, 90),
    N("l1", "Слой хранения\nфайлы данных и метаданных в объектном хранилище", 0, 520, "db", 420, 90),
], edges=[E("l1", "l2", head=False), E("l2", "l3", head=False), E("l3", "l4", head=False), E("l4", "l5", head=False)])

if __name__ == "__main__":
    run_all(D)
