#!/usr/bin/env python3
"""Глава 7 (Trino): диаграммы. Usage: python3 scripts/trino-diagrams/ch07_diagrams.py [name ...]"""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"

# ---------- Fig 7-1 / Table 7-1, 7-2: key-value -> relational ----------
D["ch07-accumulo-mapping"] = dict(items=[
    Z("Как Accumulo хранит данные: пары ключ-значение", -20, -60, 520, 420),
    N("k1", "1234 | flightdate:flightdate | 2019-11-02", 0, 0, "db", 480, 70),
    N("k2", "1234 | origin:origin | BOS", 0, 110, "db", 480, 70),
    N("k3", "5678 | flightdate:flightdate | 2019-11-02", 0, 220, "db", 480, 70),
    Z("Что видит SQL: таблица", 700, -60, 560, 420),
    N("conn", "connector\nсобирает строку по rowid", 720, 110, "g", 240, 100),
    N("tbl", "rowid | flightdate | origin\n1234 | 2019-11-02 | BOS\n5678 | 2019-11-02 | ...", 1000, 110, "p", 240, 100),
    T("Ключ: row ID, столбец, время. Одна строка таблицы = несколько пар.", 0, 400, 20, GRAY),
], edges=[E("k2", "conn"), E("conn", "tbl")])

# ---------- Fig 7-2, 7-3, 7-4: parallel read from Accumulo ----------
D["ch07-accumulo-parallel"] = dict(items=[
    N("c", "coordinator", 0, 150, "g", 220, 90),
    N("zk", "ZooKeeper\nметаданные и индекс", 340, 0, "y", 260, 100),
    N("w1", "worker 1", 340, 150, "g", 260, 80),
    N("w2", "worker 2", 340, 280, "g", 260, 80),
    N("t1", "tablet server 1", 860, 150, "db", 260, 80),
    N("t2", "tablet server 2", 860, 280, "db", 260, 80),
    T("coordinator берёт диапазоны row ID из индекса и кладёт их в split. worker читают tablet server напрямую и параллельно.", 0, 420, 18, GRAY),
], edges=[E("c", "zk", "ranges"), E("c", "w1", "split"), E("c", "w2", "split"), E("w1", "t1", "BatchScanner"), E("w2", "t2", "BatchScanner")])

# ---------- Kafka -> data lake (CTAS / INSERT SELECT) ----------
D["ch07-kafka-ctas"] = dict(items=[
    N("kt", "Kafka topic\nweb.pages\n(сообщения = строки)", 0, 100, "db", 280, 110),
    N("tr", "Trino\nSELECT: читает topic\nCTAS / INSERT SELECT", 420, 100, "g", 300, 110),
    N("lake", "Постоянное хранилище\n(HDFS, S3): ORC, partitioned_by", 860, 100, "db", 320, 110),
    N("af", "Airflow\nзапускает INSERT по расписанию", 420, 320, "y", 300, 90),
    T("Внутренние столбцы _partition_id и _partition_offset помогают не копировать одно сообщение дважды.", 0, 460, 18, GRAY),
], edges=[E("kt", "tr"), E("tr", "lake"), E("af", "tr")])

# ---------- Fig 7-5: logical plan of a federated query ----------
D["ch07-federated-plan"] = dict(items=[
    N("s1", "Scan\nflights_orc\n(хранилище, Hive)", 0, 0, "db", 240, 110),
    N("s2", "Scan\nairport\n(PostgreSQL)", 400, 0, "db", 240, 110),
    N("f", "Filter\nstate = 'AK'", 400, 190, "y", 240, 80),
    N("j", "Join\ncode = origin", 200, 340, "p", 240, 80),
    N("a", "Aggregate\nGROUP BY airport", 200, 470, "p", 240, 80),
    N("top", "TopN\nORDER BY, LIMIT", 200, 600, "g", 240, 80),
], edges=[E("s2", "f"), E("s1", "j"), E("f", "j"), E("j", "a"), E("a", "top")])

# Fig 7-6 (pushdown): skipped, the same idea is ch06-pushdown in chapter 6.

if __name__ == "__main__":
    run_all(D)
