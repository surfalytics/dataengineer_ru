#!/usr/bin/env python3
"""Chapter 6 (real-time CDC with Kafka and Debezium) diagrams. Usage: ch06_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main diagram, the whole CDC pipeline of the chapter
D["ch06-cdc-pipeline"] = dict(items=[
    N("pg", "Postgres\nтаблица items\n(изменения в WAL)", 0, 0, "db", 240, 120),
    N("src", "Debezium\nsource connector\n(Kafka Connect)", 340, 0, "p", 240, 120),
    N("tp", "Kafka topic\nс событиями\nключ = id строки", 680, 0, "y", 240, 120),
    N("snk", "OpenSearch\nsink connector\n(Kafka Connect)", 1020, 0, "p", 240, 120),
    N("os", "OpenSearch\nиндекс items\nдокумент = товар", 1360, 0, "g", 240, 120),
    N("lg", "items-loadgen\nменяет остатки", 0, 230, "n", 240, 90),
    N("rc", "Redpanda Console\nсмотрим сообщения", 680, 230, "n", 240, 90),
    N("web", "Сайт и дашборд\nищут по индексу", 1360, 230, "n", 240, 90),
], edges=[E("pg", "src"), E("src", "tp"), E("tp", "snk"), E("snk", "os"),
          E("lg", "pg", dashed=True), E("rc", "tp", dashed=True), E("web", "os", dashed=True)])

# own: polling vs CDC (book: "instead of periodically scanning entire tables")
D["ch06-polling-vs-cdc"] = dict(items=[
    T("Опрос таблицы раз в несколько часов", 0, -50, 22, "#e03131"),
    N("t1", "Таблица items", 0, 0, "db", 240, 90),
    N("q1", "Запрос по расписанию:\nчто изменилось?", 340, 0, "n", 280, 90),
    N("c1", "Копия данных\n(отстаёт на часы)", 720, 0, "n", 240, 90),
    N("b1", "Удалённые строки\nне видны", 0, 170, "r", 240, 90),
    N("b2", "Промежуточные\nизменения теряются", 340, 170, "r", 280, 90),
    N("b3", "Тяжёлый запрос\nк основной базе", 720, 170, "r", 240, 90),
    T("CDC: читаем журнал базы", 0, 350, 22, "#2f9e44"),
    N("t2", "Таблица items\n+ WAL", 0, 400, "db", 240, 90),
    N("q2", "Debezium читает\nкаждое изменение", 340, 400, "p", 280, 90),
    N("c2", "События c, u, d\nв Kafka сразу", 720, 400, "y", 240, 90),
    N("g1", "Видны вставки,\nобновления и удаления", 340, 570, "g", 280, 90),
], edges=[E("t1", "q1"), E("q1", "c1"), E("b1", "b2", head=False), E("b2", "b3", head=False),
          E("t2", "q2"), E("q2", "c2"), E("q2", "g1", dashed=True)])

# own: initial snapshot, then streaming; order of events in the topic
D["ch06-snapshot-streaming"] = dict(items=[
    N("st", "Старт\nконнектора", 0, 0, "n", 200, 90),
    N("sn", "Начальный snapshot:\nчитает всю таблицу", 280, 0, "db", 260, 90),
    N("sm", "Режим streaming:\nчитает WAL", 620, 0, "p", 260, 90),
    T("Журнал topic по порядку", 280, 140, 20, "#495057"),
    N("l1", "op = r\n× 1000 строк", 280, 190, "db", 200, 90),
    N("l2", "op = u\nid = 100", 560, 190, "p", 200, 90),
    N("l3", "op = c\nid = 1001", 840, 190, "g", 200, 90),
    N("l4", "op = d\nid = 1000", 1120, 190, "r", 200, 90),
    N("l5", "tombstone\nключ 1000, значение null", 1400, 190, "n", 260, 90),
], edges=[E("st", "sn"), E("sn", "sm"), E("sn", "l1", dashed=True), E("sm", "l2", dashed=True),
          E("l1", "l2"), E("l2", "l3"), E("l3", "l4"), E("l4", "l5")])

# own: event envelope and SMT (unwrap, extractKey)
D["ch06-envelope-smt"] = dict(items=[
    N("env", "Событие Debezium\nbefore: строка до\nafter: строка после\nsource: таблица, lsn\nop: r / c / u / d", 0, 0, "y", 280, 170),
    N("unw", "SMT unwrap\nExtractNewRecordState\nоставляет after", 380, 40, "pu", 280, 100),
    N("flat", "Плоское значение:\nid, name, category,\nprice, inventory", 760, 0, "g", 280, 170),
    N("k1", "Ключ из Debezium\n{\"id\": 100}", 0, 270, "y", 280, 90),
    N("k2", "SMT extractKey\nExtractField$Key\nполе id", 380, 270, "pu", 280, 90),
    N("k3", "Ключ сообщения:\n100", 760, 270, "g", 280, 90),
    T("Ключ = id: события одной строки идут по порядку, а sink берёт его как ID документа", 0, 420, 18, "#495057"),
], edges=[E("env", "unw"), E("unw", "flat"), E("k1", "k2"), E("k2", "k3")])

if __name__ == "__main__":
    run_all(D)
