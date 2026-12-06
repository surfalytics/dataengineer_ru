#!/usr/bin/env python3
"""Chapter 7 (real-time dashboard with ClickHouse) diagrams. Usage: ch07_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main diagram, the whole pipeline of the chapter (the book has no figure for it)
D["ch07-flash-sale-pipeline"] = dict(items=[
    N("lg", "flashsale-loadgen\nпишет покупки\nFLASH2025", 0, 230, "n", 240, 100),
    N("pg", "Postgres\nтаблица purchases\n(изменения в WAL)", 0, 0, "db", 240, 120),
    N("dbz", "Debezium\nsource connector\n(Kafka Connect)", 340, 0, "p", 240, 120),
    N("tp", "Kafka topic\ndbz.public.purchases", 680, 0, "y", 240, 120),
    N("ch", "ClickHouse\nKafka-таблица, view,\nMergeTree purchases", 1020, 0, "g", 260, 120),
    N("st", "Streamlit\nдашборд\nlocalhost:8501", 1380, 0, "pu", 240, 120),
    N("sup", "Superset из главы 4\nданные старше 5 минут", 1020, 230, "n", 260, 100),
], edges=[E("pg", "dbz"), E("dbz", "tp"), E("tp", "ch"), E("ch", "st"),
          E("lg", "pg", dashed=True)])

# book: list of 4 components (the book leaves "{ a visual goes here}"), mapped to our tools
D["ch07-realtime-layers"] = dict(items=[
    N("l1", "Слой загрузки\nCDC, события\nприложений, датчики", 0, 0, "y", 280, 110),
    N("l2", "Движок потоковой\nобработки\nпреобразования и агрегаты", 380, 0, "p", 280, 110),
    N("l3", "Слой хранения\nбаза для быстрых\nаналитических запросов", 760, 0, "g", 280, 110),
    N("l4", "Слой визуализации\nдашборды с живыми\nметриками", 1140, 0, "pu", 280, 110),
    N("t1", "В главе:\nDebezium + Kafka", 0, 220, "n", 280, 90),
    N("t2", "В главе:\nmaterialized view\nв ClickHouse", 380, 220, "n", 280, 100),
    N("t3", "В главе:\nClickHouse MergeTree", 760, 220, "n", 280, 90),
    N("t4", "В главе:\nStreamlit", 1140, 220, "n", 280, 90),
], edges=[E("l1", "l2"), E("l2", "l3"), E("l3", "l4"),
          E("l1", "t1", dashed=True, head=False), E("l2", "t2", dashed=True, head=False),
          E("l3", "t3", dashed=True, head=False), E("l4", "t4", dashed=True, head=False)])

# own: how the three ClickHouse objects work together
D["ch07-kafka-engine-mv"] = dict(items=[
    N("tp", "Kafka topic\ndbz.public.purchases", 0, 0, "y", 260, 110),
    N("raw", "purchases_raw\nдвижок Kafka\nсвой offset, данные не хранит", 380, 0, "p", 300, 110),
    N("mv", "mv_purchases\nmaterialized view\nсрабатывает на каждую порцию", 780, 0, "pu", 320, 110),
    N("mt", "purchases\nMergeTree\nхранит строки на диске", 1200, 0, "g", 280, 110),
    N("q", "Запросы дашборда\nSELECT ... FROM purchases", 1200, 230, "n", 280, 90),
    N("no", "Читать purchases_raw\nнапрямую нельзя:\nпрочитанное не вернуть", 380, 230, "r", 300, 100),
], edges=[E("tp", "raw"), E("raw", "mv"), E("mv", "mt"), E("q", "mt"),
          E("no", "raw", dashed=True)])

# own (our addition): an update creates a second row in MergeTree; ReplacingMergeTree + FINAL keeps the latest
D["ch07-update-duplicates"] = dict(items=[
    N("up", "Postgres:\nUPDATE purchases\nSET status = 2 WHERE id = 1", 0, 0, "db", 300, 110),
    N("ev", "Debezium: второе\nсобытие для id = 1", 400, 0, "p", 260, 110),
    N("mt", "MergeTree purchases\nid = 1 лежит дважды\nSUM считает покупку 2 раза", 760, 0, "r", 340, 110),
    N("rm", "ReplacingMergeTree\n(updated_at)\nесть версия новее\nстарая версия уйдёт", 760, 230, "g", 340, 120),
    N("fin", "SELECT ... FINAL\nодна строка на id,\nstatus = 2", 1200, 230, "g", 280, 110),
], edges=[E("up", "ev"), E("ev", "mt"), E("ev", "rm", dashed=True), E("rm", "fin")])

if __name__ == "__main__":
    run_all(D)
