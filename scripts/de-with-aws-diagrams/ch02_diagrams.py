#!/usr/bin/env python3
"""Chapter 2 (data management architectures) diagrams. Usage: ch02_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- main: evolution of analytic architectures ----------
D["ch02-evolution"] = dict(items=[
    N("a", "1980-е\nBatch-обработка\nна мейнфреймах", 0, 0, "n", 260, 100),
    N("b", "1990-е\nХранилища данных:\nOLAP отдельно от OLTP", 320, 0, "p", 260, 100),
    N("c", "Середина 2000-х\nAppliance-хранилища\nTeradata, Netezza", 640, 0, "p", 260, 100),
    N("d", "2010-е\nHadoop и HDFS\nдля больших данных", 640, 170, "y", 260, 100),
    N("e", "Облако: S3, EMR (2009),\nRedshift (2013),\nэластичный масштаб", 320, 170, "g", 260, 100),
    N("f", "2020\nData lake и lakehouse:\nгибкость плюс транзакции", 0, 170, "pu", 260, 100),
], edges=[E("a", "b"), E("b", "c"), E("c", "d"), E("d", "e"), E("e", "f")])

# ---------- figures 2.2 and 2.3: star vs snowflake ----------
D["ch02-star-snowflake"] = dict(items=[
    Z("Star schema: измерения денормализованы", -20, -40, 940, 480),
    N("fact", "sales_fact\nsale_id, store_id, product_id,\ndate_id, price, quantity", 300, 150, "y", 300, 120),
    N("ds", "dim_store\nгород, регион, страна", 0, 160, "p", 240, 100),
    N("dp", "dim_product\nназвание, категория,\nбренд (в одной таблице)", 660, 160, "p", 240, 100),
    N("dd", "dim_date\nдень, неделя, месяц", 330, 0, "p", 240, 80),
    N("de", "dim_employee\nимя, отдел", 330, 330, "p", 240, 80),
    Z("Snowflake: измерение разбито на связанные таблицы", 1000, -40, 700, 480),
    N("fact2", "sales_fact", 1040, 160, "y", 200, 100),
    N("dp2", "dim_product\nназвание, category_id", 1340, 160, "p", 240, 100),
    N("dc", "dim_category\nкатегория, отдел", 1340, 330, "g", 240, 80),
    T("Меньше дублей, но на каждом уровне лишний join", 1020, 450, 18, "#2f9e44"),
], edges=[E("ds", "fact"), E("dp", "fact"), E("dd", "fact"), E("de", "fact"),
          E("dp2", "fact2"), E("dc", "dp2")])

# ---------- figures 2.7 and 2.8: ETL vs ELT ----------
D["ch02-etl-elt"] = dict(items=[
    Z("ETL: преобразование до загрузки", -20, -50, 1260, 230),
    N("s1", "Источники:\nбазы, файлы, SaaS", 0, 0, "n", 220, 100),
    N("t1", "Внешний движок\nGlue, Spark, Informatica:\nочистка и преобразование", 340, 0, "g", 280, 100),
    N("w1", "Хранилище:\nготовые таблицы", 740, 0, "p", 240, 100),
    Z("ELT: преобразование после загрузки", -20, 250, 1260, 330),
    N("s2", "Источники:\nбазы, файлы, SaaS", 0, 330, "n", 220, 100),
    N("st", "Staging в хранилище:\nданные как есть", 340, 330, "y", 280, 100),
    N("w2", "Хранилище:\nSQL-преобразование\nпараллельно (MPP)", 740, 330, "p", 280, 100),
    N("pr", "Production\nтаблицы", 1090, 330, "g", 130, 100),
    T("Главное различие: где идёт преобразование", 340, 490, 18, "#2f9e44"),
], edges=[E("s1", "t1"), E("t1", "w1"), E("s2", "st"), E("st", "w2"), E("w2", "pr")])

# ---------- figure 2.9: five layers of a data lake ----------
D["ch02-lake-layers"] = dict(items=[
    N("src", "Источники:\nбазы, потоки,\nSaaS, файлы", 0, 0, "n", 200, 110),
    N("ing", "Ingestion layer\nDMS, Kinesis Firehose,\nAppFlow", 300, 0, "g", 240, 110),
    Z("Storage layer: объектное хранилище (S3)", 640, -50, 780, 210),
    N("land", "Landing / raw\nзона", 680, 0, "y", 200, 110),
    N("cln", "Clean / transform\nзона", 920, 0, "y", 200, 110),
    N("cur", "Curated / enriched\nзона", 1160, 0, "y", 200, 110),
    N("proc", "Processing layer\nGlue, EMR:\nочистка и обогащение", 800, 270, "q", 280, 110),
    N("cat", "Catalog and search layer\nтехнический и бизнес-каталог", 300, 270, "pu", 340, 110),
    N("con", "Consumption layer\nSQL, BI, машинное обучение", 1160, 270, "p", 260, 110),
], edges=[E("src", "ing"), E("ing", "land"), E("land", "cln"), E("cln", "cur"),
          E("proc", "cln", dashed=True), E("proc", "cur", dashed=True),
          E("cat", "land", dashed=True), E("cur", "con")])

if __name__ == "__main__":
    run_all(D)
