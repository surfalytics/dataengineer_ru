#!/usr/bin/env python3
"""Глава 12 (Trino): диаграммы. Usage: python3 scripts/trino-diagrams/ch12_diagrams.py [name ...]"""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"

# ---------- Карта главы: от симптома к настройке ----------
D["ch12-tuning-map"] = dict(items=[
    N("ui", "Web UI\nчто тормозит?", 0, 0, "p", 220, 110),
    N("sql", "Запрос\nстатистика, порядок join", 300, 0, "g", 220, 110),
    N("mem", "Память\nлимиты query и узла", 600, 0, "g", 220, 110),
    N("par", "Параллелизм и сеть\ntask, split, exchange", 900, 0, "g", 220, 110),
    N("jvm", "JVM\nheap и GC", 1200, 0, "g", 220, 110),
    N("rg", "Нагрузка\nresource groups,\nотдельные cluster", 1500, 0, "y", 220, 110),
    T("Сначала смотрим, потом настраиваем от запроса к узлу, в конце делим нагрузку.", 0, 180, 20, GRAY),
], edges=[E("ui", "sql"), E("sql", "mem"), E("mem", "par"), E("par", "jvm"), E("jvm", "rg")])

# ---------- Состояния запроса ----------
D["ch12-query-states"] = dict(items=[
    N("queued", "QUEUED\nждёт по правилам\nresource group", 0, 0, "n", 240, 110),
    N("planning", "PLANNING\nстроится план", 340, 0, "p", 240, 110),
    N("running", "RUNNING\nтуда и обратно с BLOCKED", 680, 0, "g", 260, 110),
    N("finished", "FINISHED", 1040, 0, "g", 240, 110),
    N("blocked", "BLOCKED\nнет split, ресурсов\nили клиент не читает", 680, 220, "y", 260, 110),
    N("failed", "USER ERROR\nUSER CANCELLED\nили другая ошибка", 1040, 220, "r", 240, 110),
    T("BLOCKED сам по себе нормален. Если запрос застрял в нём, смотрим память и клиента.", 0, 400, 20, GRAY),
], edges=[E("queued", "planning"), E("planning", "running"), E("running", "finished"),
          E("running", "blocked", head=False), E("running", "failed")])

# ---------- Fig 12-5: стадии count(*) ----------
D["ch12-count-stages"] = dict(items=[
    Z("Stage 1: на каждом worker", -20, -60, 360, 520),
    N("w1", "worker 1\nчитает свои split,\nчастичный count", 0, 0, "g", 320, 110),
    N("w2", "worker 2\nчитает свои split,\nчастичный count", 0, 170, "g", 320, 110),
    N("w3", "worker 3\nчитает свои split,\nчастичный count", 0, 340, "g", 320, 110),
    Z("Stage 0: coordinator", 480, -60, 360, 520),
    N("s0", "один task\nсумма частичных count\nокончательный результат", 500, 170, "p", 320, 110),
    T("SELECT count(*) FROM lineitem: два stage.", 0, 520, 20, GRAY),
], edges=[E("w1", "s0"), E("w2", "s0"), E("w3", "s0")])

# ---------- Память: пример кластера из книги ----------
D["ch12-memory-layout"] = dict(items=[
    Z("Один worker: 50 GB физической памяти", -20, -60, 780, 560),
    N("os", "ОС, мониторинг и другие процессы вне JVM: около 12 GB", 0, 10, "n", 740, 90),
    Z("JVM heap: -Xmx 38 GB", 0, 150, 740, 310),
    N("head", "Запас памяти\n9 GB\nmemory.heap-headroom-per-node", 20, 230, "y", 330, 120),
    N("node", "Лимит одного query на worker\n16 GB\nquery.max-memory-per-node", 390, 230, "g", 330, 120),
    Z("Весь cluster: 10 worker", 900, -60, 500, 560),
    N("gmax", "query.max-memory\n50 GB\nлимит query на все worker", 930, 80, "p", 440, 120),
    N("gtotal", "query.max-total-memory\n60 GB\nлимит с учётом всей памяти query", 930, 300, "p", 440, 120),
    T("Лимит 16 GB на worker вдвое выше средней доли (50 GB на 8 партиций): запас на data skew.", 0, 540, 20, GRAY),
], edges=[E("node", "gmax"), E("gmax", "gtotal")])

# ---------- Resource groups и selectors ----------
D["ch12-resource-groups"] = dict(items=[
    N("q1", "CREATE TABLE ...\n(DATA_DEFINITION)", 0, 0, "p", 260, 100),
    N("s1", "селектор 1\nqueryType =\nDATA_DEFINITION", 400, 0, "y", 260, 100),
    N("g1", "ddl\nдо 10 одновременно\nочередь 100, память 10%", 800, 0, "g", 320, 100),
    N("q2", "SELECT ...", 0, 220, "p", 260, 100),
    N("s2", "селектор 2\nбез условий\n(catchall)", 400, 220, "y", 260, 100),
    N("g2", "ad-hoc\n1 одновременно\nочередь 50, память 100%", 800, 220, "g", 320, 100),
    T("Селекторы идут сверху вниз, первое совпадение выбирает группу. Очередь полна: запрос отклоняется.", 0, 400, 20, GRAY),
], edges=[E("q1", "s1"), E("s1", "g1"), E("q2", "s2"), E("s2", "g2"), E("s1", "s2", dashed=True)])

if __name__ == "__main__":
    run_all(D)
