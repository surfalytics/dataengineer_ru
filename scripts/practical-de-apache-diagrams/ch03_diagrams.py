#!/usr/bin/env python3
"""Глава 3 (пакетный ETL на Spark). Usage: ch03_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- main: medallion architecture ----------
D["ch03-medallion"] = dict(items=[
    N("pg", "Postgres:\nusers, items,\npurchases", 0, 0, "p", 260, 100),
    N("js", "MinIO:\nJSON-события\nпросмотров", 0, 180, "p", 260, 100),
    N("br", "Слой bronze\nсырые данные,\nкопия источника", 480, 70, "y", 280, 130),
    N("si", "Слой silver\nпроверенные и\nобогащённые данные", 960, 70, "pu", 280, 130),
    N("go", "Слой gold\nагрегаты и модели\nдля бизнеса", 1440, 70, "g", 280, 130),
    N("brn", "1:1 со схемой источника,\npartition под частые фильтры", 440, 290, "q", 360, 80),
    N("sin", "valid_email, full_name, total_price,\nсоединения со справочниками", 900, 290, "q", 400, 80),
    N("gon", "Customer 360°, продажи по дням\n(в следующей главе)", 1400, 290, "q", 360, 80),
], edges=[E("pg", "br", "JDBC"), E("js", "br", "JSON"), E("br", "si", "очистка"), E("si", "go", "агрегаты")])

# ---------- three Spark jobs ----------
D["ch03-etl-jobs"] = dict(items=[
    N("pg", "Postgres\nusers, items, purchases\n(роль только для чтения)", 0, 0, "p", 300, 110),
    N("js", "JSON-события\nпросмотров\n(MinIO или папка)", 0, 200, "p", 300, 110),
    N("j1", "Задание 1:\npostgres_loader.py\nJDBC + приведение типов", 440, 0, "g", 320, 110),
    N("j2", "Задание 2:\nminio_loader.py\nspark.read.json", 440, 200, "g", 320, 110),
    N("b1", "bronze.users\nbronze.items\nbronze.purchases", 900, 0, "y", 280, 110),
    N("b2", "bronze.pageviews", 900, 200, "y", 280, 110),
    N("j3", "Задание 3:\nbronze_to_silver_\ntransformer.py", 1320, 100, "g", 320, 110),
    N("s", "silver.users\nsilver.items\nsilver.purchases_enriched\nsilver.pageviews_by_items", 1780, 80, "pu", 340, 150),
], edges=[E("pg", "j1"), E("js", "j2"), E("j1", "b1"), E("j2", "b2"), E("b1", "j3"), E("b2", "j3"), E("j3", "s")])

# ---------- how silver tables are enriched ----------
D["ch03-silver-enrich"] = dict(items=[
    N("p", "bronze.purchases\nid, user_id, item_id,\nquantity, purchase_price", 0, 0, "y", 300, 110),
    N("u", "bronze.users\nemail", 0, 170, "y", 300, 90),
    N("i", "bronze.items\nname, category", 0, 330, "y", 300, 90),
    N("sp", "silver.purchases_enriched\n+ total_price = quantity × price\n+ user_email, item_name, item_category\n+ purchase_date, purchase_hour из created_at", 700, 100, "pu", 520, 190),
    N("pv", "bronze.pageviews\nuser_id, url, channel,\nreceived_at", 0, 560, "y", 300, 110),
    N("parse", "Разбор url\n/{page}/{item_id}:\nколонки page и item_id", 440, 560, "g", 340, 110),
    N("i2", "bronze.items\nname, category", 440, 760, "y", 340, 90),
    N("spv", "silver.pageviews_by_items\nстроки без item_id отброшены,\nк остальным добавлены\nitem_name и item_category", 920, 560, "pu", 440, 150),
], edges=[E("p", "sp"), E("u", "sp"), E("i", "sp"), E("pv", "parse"), E("parse", "spv"), E("i2", "spv")])

# ---------- overwrite vs overwritePartitions ----------
D["ch03-overwrite-partitions"] = dict(items=[
    N("n1", "Новые данные:\nизменился только день 2", 0, 0, "p", 320, 100),
    N("o1", "overwrite", 440, 0, "r", 240, 100),
    N("r1", "Заменены все partition:\nдни 1, 2 и 3 записаны заново", 820, 0, "r", 440, 100),
    N("n2", "Новые данные:\nизменился только день 2", 0, 240, "p", 320, 100),
    N("o2", "overwritePartitions", 440, 240, "g", 240, 100),
    N("r2", "Заменён только день 2,\nдни 1 и 3 не тронуты", 820, 240, "g", 440, 100),
    T("Для больших таблиц второй способ быстрее, а повторный запуск даёт тот же результат", 0, 400, 18, "#2f9e44"),
], edges=[E("n1", "o1"), E("o1", "r1"), E("n2", "o2"), E("o2", "r2")])

if __name__ == "__main__":
    run_all(D)
