#!/usr/bin/env python3
"""Глава 13 (Trino): диаграммы. Usage: python3 scripts/trino-diagrams/ch13_diagrams.py [name ...]"""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"

# ---------- Несколько cluster: одинаковые и разные ----------
D["ch13-multi-clusters"] = dict(items=[
    Z("Одинаковые cluster", -20, -60, 760, 420),
    N("u1", "Пользователи", 0, 110, "p", 180, 80),
    N("lb", "Load balancer", 260, 110, "y", 180, 80),
    N("c1", "Cluster A\n(свой Kubernetes)", 520, 0, "g", 200, 90),
    N("c2", "Cluster B\n(Kubernetes в облаке,\nдля пиков)", 520, 200, "g", 200, 100),
    Z("Разные cluster", 860, -60, 800, 420),
    N("adhoc", "Cluster ad hoc\nбыстрые запросы\nаналитиков", 880, 0, "g", 220, 100),
    N("batch", "Cluster batch\nдолгие ETL-задачи", 880, 200, "g", 220, 100),
    N("src1", "Источники для BI\n(рядом с cluster)", 1380, 0, "db", 240, 100),
    N("src2", "Озеро данных\n(другие права доступа)", 1380, 200, "db", 240, 100),
    T("Одинаковые: обновление без простоя и устойчивость к отказу coordinator. Разные: свои данные, права и настройки.", 0, 400, 20, GRAY),
], edges=[E("u1", "lb"), E("lb", "c1"), E("lb", "c2"), E("adhoc", "src1"), E("batch", "src2")])

# ---------- Платформы запуска ----------
D["ch13-platforms"] = dict(items=[
    N("bm", "Bare-metal серверы\nстановятся редкими", 0, 60, "n", 260, 100),
    N("vm", "Виртуальные машины\nчаще всего сейчас", 400, 60, "y", 260, 100),
    N("ct", "Контейнеры и Kubernetes\nстановятся стандартом", 800, 60, "g", 280, 100),
    T("Где запускают: частное облако (OpenStack), AWS, Google Cloud, Azure или смесь.", 0, 240, 20, GRAY),
], edges=[E("bm", "vm", "тренд"), E("vm", "ct", "тренд")])

# ---------- Миграция с Hive как начало ----------
D["ch13-hive-migration"] = dict(items=[
    N("hdfs", "HDFS, S3 и похожие\nхранилища с данными Hive", 0, 100, "db", 280, 110),
    N("tr", "Trino\nHive connector", 440, 100, "g", 240, 110),
    N("bi", "SQL-клиенты\nи дашборды", 840, 100, "p", 240, 110),
    Z("Потом добавляют другие источники", 300, 320, 560, 230),
    N("o1", "MySQL, MongoDB,\nElasticsearch", 330, 390, "db", 240, 100),
    N("o2", "Kafka, Cassandra,\nSnowflake", 600, 390, "db", 240, 100),
    T("Первая задача (SQL к данным в HDFS и S3) часто открывает путь к остальным.", 0, 600, 20, GRAY),
], edges=[E("hdfs", "tr", "читает"), E("tr", "bi", "SQL"), E("tr", "o1", "", True), E("tr", "o2", "", True)])

if __name__ == "__main__":
    run_all(D)
