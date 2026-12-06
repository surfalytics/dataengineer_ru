#!/usr/bin/env python3
"""Chapter 14 (transactional data lakes) diagrams. Usage: ch14_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: what Hive lakes lack and what table formats add (main diagram)
D["ch14-hive-vs-table-formats"] = dict(items=[
    T("Озеро на Hive", 0, -45, 22, "#e03131"),
    T("Открытый table format", 440, -45, 22, "#1971c2"),
    T("Что получаем", 900, -45, 22, "#2f9e44"),
    N("h1", "Нельзя изменить строку:\nпереписывают всю партицию", 0, 20, "r", 320, 110),
    N("h2", "Нет транзакций:\nзапрос видит половину\nновых файлов", 0, 170, "r", 320, 110),
    N("h3", "Два job пишут вместе:\nтаблица может остаться\nв сломанном состоянии", 0, 320, "r", 320, 110),
    N("tf", "Метаданные таблицы\n+ порядок файлов\nв объектном хранилище\n\nDelta Lake, Hudi, Iceberg", 440, 145, "p", 340, 180),
    N("g1", "ACID-транзакции", 900, 0, "g", 300, 90),
    N("g2", "Обновление на уровне записи", 900, 130, "g", 300, 90),
    N("g3", "Schema evolution", 900, 260, "g", 300, 90),
    N("g4", "Time travel", 900, 390, "g", 300, 90),
], edges=[E("h1", "tf"), E("h2", "tf"), E("h3", "tf"),
          E("tf", "g1"), E("tf", "g2"), E("tf", "g3"), E("tf", "g4")])

# Fig 14.1 + text: COW vs MOR
D["ch14-cow-vs-mor"] = dict(items=[
    T("Copy-on-write (COW)", 0, -45, 22, "#1971c2"),
    T("Merge-on-read (MOR)", 520, -45, 22, "#9c36b5"),
    N("c1", "Удалили или изменили запись", 0, 0, "n", 400, 80),
    N("c2", "Затронутые файлы переписаны целиком:\nесть новая копия с изменением", 0, 140, "p", 400, 100),
    N("c3", "Новый snapshot указывает\nна новые файлы", 0, 300, "p", 400, 90),
    N("c4", "Чтение быстрое: читаем готовые файлы", 0, 450, "g", 400, 80),
    N("c5", "Подходит: записи редкие,\nчтений много", 0, 590, "y", 400, 90),
    N("m1", "Удалили или изменили запись", 520, 0, "n", 400, 80),
    N("m2", "Старые файлы не трогаем:\nпишем маленький delete-файл\nи файл с новой версией строки", 520, 140, "pu", 400, 110),
    N("m3", "Запись быстрая", 520, 310, "g", 400, 80),
    N("m4", "Чтение медленнее: движок склеивает\nбазовый файл с delete-файлами", 520, 450, "r", 400, 90),
    N("m5", "Подходит: записей много.\nCompaction ночью делает чтение быстрым", 520, 600, "y", 400, 100),
], edges=[E("c1", "c2"), E("c2", "c3"), E("c3", "c4"), E("c4", "c5"),
          E("m1", "m2"), E("m2", "m3"), E("m3", "m4"), E("m4", "m5")])

# Fig 14.2: Iceberg file structure
D["ch14-iceberg-layout"] = dict(items=[
    N("cat", "Glue Data Catalog\nхранит адрес текущего metadata.json", 360, 0, "db", 480, 90),
    Z("S3: префикс metadata/", -30, 150, 1280, 560),
    N("m0", "00000-….metadata.json\nпрошлая версия", 90, 230, "n", 400, 90),
    N("m1", "00001-….metadata.json\nтекущая версия: схема, партиции,\nсписок snapshot", 700, 230, "p", 440, 110),
    N("l0", "snap-1-….avro\nmanifest list snapshot 1", 90, 410, "n", 400, 90),
    N("l1", "snap-2-….avro\nmanifest list snapshot 2", 700, 410, "pu", 440, 90),
    N("ma", "Manifest A\nпо каждому файлу: партиция,\nчисло строк, min и max", 90, 580, "y", 400, 100),
    N("mb", "Manifest B\nновые файлы\nsnapshot 2", 700, 580, "y", 440, 100),
    Z("S3: префикс data/", -30, 760, 1280, 190),
    N("d1", "data-1.parquet", 90, 830, "g", 190, 80),
    N("d2", "data-2.parquet", 320, 830, "g", 190, 80),
    N("d3", "data-3.parquet", 700, 830, "g", 440, 80),
], edges=[E("cat", "m1"), E("cat", "m0", dashed=True),
          E("m0", "l0"), E("m1", "l1"), E("m1", "l0", dashed=True),
          E("l0", "ma"), E("l1", "ma", dashed=True), E("l1", "mb"),
          E("ma", "d1"), E("ma", "d2"), E("mb", "d3")])

# own: maintenance of an Iceberg table (hands-on numbers of the book)
D["ch14-iceberg-maintenance"] = dict(items=[
    N("s1", "INSERT\nsnapshot 1: все категории", 0, 0, "p", 270, 100),
    N("s2", "DELETE Documentary\nsnapshot 2: данные остались\nв файлах", 340, 0, "p", 270, 110),
    N("s3", "OPTIMIZE\nsnapshot 3: мелкие файлы\nсклеены в крупные", 680, 0, "pu", 270, 110),
    N("s4", "VACUUM\nстарые snapshot и их\nфайлы удалены", 1020, 0, "r", 270, 110),
    N("n1", "136 объектов\n789 KB", 0, 190, "n", 270, 90),
    N("n2", "в S3 ничего не убавилось:\nвидна старая версия", 340, 190, "n", 270, 90),
    N("n3", "файлов данных: 116 → 15\nв S3: 155 объектов, 1 MB", 680, 190, "y", 270, 90),
    N("n4", "27 объектов\n273 KB", 1020, 190, "g", 270, 90),
], edges=[E("s1", "s2"), E("s2", "s3"), E("s3", "s4"),
          E("s1", "n1", dashed=True), E("s2", "n2", dashed=True),
          E("s3", "n3", dashed=True), E("s4", "n4", dashed=True)])

if __name__ == "__main__":
    run_all(D)
