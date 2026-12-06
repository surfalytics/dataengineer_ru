#!/usr/bin/env python3
"""Chapter 6 (snapshots) diagrams. Usage: ch06_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Tables 6-1..6-4 (idea): a snapshot keeps every version of a row (main diagram of the chapter)
D["ch06-snapshot-idea"] = dict(items=[
    N("src0", "Источник, день 1:\nклиент 100,\nштат NH", 0, 0, "db", 260, 110),
    N("src1", "Источник, день 2:\nтот же клиент 100,\nштат FL (история потеряна)", 0, 240, "r", 300, 110),
    N("snap", "dbt snapshot\nсравнивает источник\nс таблицей-снимком", 440, 120, "y", 280, 110),
    N("old", "Строка 1: NH\ndbt_valid_from = день 1\ndbt_valid_to = день 2", 880, 0, "n", 300, 110),
    N("new", "Строка 2: FL\ndbt_valid_from = день 2\ndbt_valid_to = null\n(активная версия)", 880, 240, "g", 300, 120),
], edges=[E("src0", "snap"), E("src1", "snap"), E("snap", "old"), E("snap", "new")])

# Text of "Monitor for Row Changes" + "Check Strategy": which strategy to choose
D["ch06-strategy-choice"] = dict(items=[
    N("q", "В источнике есть\nнадёжный timestamp\nизменения строки?", 0, 150, "y", 280, 120),
    N("ts", "strategy: timestamp\nupdated_at: колонка\n(выбор по умолчанию)", 440, 0, "g", 300, 110),
    N("chk", "strategy: check\nнужно решить, какие\nколонки проверять", 440, 300, "pu", 300, 110),
    N("all", "check_cols: all\nпросто, но сложный SQL;\nтолько для малых таблиц", 900, 180, "n", 320, 110),
    N("lst", "check_cols: список\nнужно следить за\nновыми колонками", 900, 330, "p", 320, 110),
    N("hash", "check_cols: [hash_diff]\nхеш считает ETL;\nлучший вариант check", 900, 480, "g", 320, 110),
], edges=[E("q", "ts", "да"), E("q", "chk", "нет"), E("chk", "all"), E("chk", "lst"), E("chk", "hash")])

# Section "Using Snapshots in Downstream Models": join fanout and two fixes
D["ch06-downstream-join"] = dict(items=[
    N("ord", "Заказы:\n1 строка на заказ", 0, 0, "db", 240, 100),
    N("snp", "Снимок клиентов:\nу клиента может быть\nнесколько версий", 0, 220, "pu", 280, 110),
    N("naive", "join только по customer_id:\nзаказ дублируется\n(1005 строк вместо 1000)", 420, 100, "r", 340, 120),
    N("act", "Активная версия:\nwhere dbt_valid_to is null\nклиент как сейчас", 960, 0, "y", 320, 110),
    N("pit", "Версия на момент заказа:\nдата заказа между\nvalid_from и valid_to", 960, 220, "g", 320, 110),
], edges=[E("ord", "naive"), E("snp", "naive"), E("naive", "act", "решение 1"), E("naive", "pit", "решение 2")])

# Table 6-9, 6-10: a change between two snapshot runs is lost
D["ch06-missed-change"] = dict(items=[
    T("Заказ 21 в источнике (время в ночь на 7 марта)", 0, -50, 20, "#1971c2"),
    N("s1", "21:00\nstatus = placed", 0, 0, "n", 240, 90),
    N("s2", "22:10\nstatus = shipped\n(ошибка сотрудника)", 340, 0, "r", 260, 90),
    N("s3", "22:40\nstatus = placed\n(исправление)", 700, 0, "n", 260, 90),
    N("r1", "Запуск снимка 22:00\nвидит: placed", 0, 220, "y", 260, 90),
    N("r2", "Запуск снимка 23:00\nвидит: placed (22:40)", 700, 220, "y", 280, 90),
    N("lost", "В снимке нет строки\nshipped: изменение\nпотеряно", 340, 400, "r", 260, 100),
], edges=[E("s1", "s2"), E("s2", "s3"), E("s1", "r1", dashed=True), E("s3", "r2", dashed=True), E("r1", "lost"), E("r2", "lost")])

if __name__ == "__main__":
    run_all(D)
