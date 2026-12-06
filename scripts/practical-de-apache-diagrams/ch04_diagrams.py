#!/usr/bin/env python3
"""Глава 4 (визуализация в Superset). Usage: ch04_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- main: silver -> Trino -> gold -> Superset ----------
D["ch04-silver-to-dashboard"] = dict(items=[
    N("si", "Таблицы silver\npurchases_enriched,\npageviews_by_items", 0, 0, "pu", 300, 120),
    N("tr", "Trino\nзапросы CTAS", 480, 0, "g", 260, 120),
    N("go", "Таблицы gold\nчетыре агрегата\nпод KPI", 920, 0, "y", 280, 120),
    N("ss", "Superset\nSQL Lab и charts", 1380, 0, "p", 280, 120),
    N("db", "Дашборд\nOneShop Analytics", 1840, 0, "g", 300, 120),
    T("Superset читает таблицы gold тоже через Trino", 480, 200, 18, "#2f9e44"),
], edges=[E("si", "tr", "читает"), E("tr", "go", "создаёт"), E("go", "ss", "SQL"), E("ss", "db", "сборка")])

# ---------- Docker stack ----------
D["ch04-stack"] = dict(items=[
    N("br", "Браузер\nlocalhost:8088", 0, 0, "p", 260, 100),
    N("ss", "Superset\nBI-приложение", 480, 0, "g", 280, 100),
    N("tr", "Trino\nдвижок запросов", 1000, 0, "g", 280, 100),
    N("rc", "REST catalog\nметаданные Iceberg", 1520, -120, "y", 320, 100),
    N("mn", "MinIO\nфайлы Parquet", 1520, 120, "y", 320, 100),
    N("sd", "superset-db\n(Postgres)\nметаданные Superset", 480, 220, "q", 300, 110),
], edges=[E("br", "ss"), E("ss", "tr", "SQLAlchemy"), E("tr", "rc", "схема"), E("tr", "mn", "данные"), E("ss", "sd")])

# ---------- conversion join ----------
D["ch04-conversion-join"] = dict(items=[
    N("pv", "silver.pageviews_by_items\nitem_id, user_id,\nreceived_at", 0, 0, "y", 340, 110),
    N("pe", "silver.purchases_enriched\nitem_id, user_id,\npurchase_date", 0, 220, "y", 340, 110),
    N("jn", "LEFT JOIN по товару,\nпользователю и дню", 520, 110, "g", 320, 110),
    N("rs", "gold.top_converting_items\nконверсия =\nпокупки / просмотры", 1020, 110, "pu", 360, 130),
    T("Три просмотра за день и одна покупка дают три строки: покупки считаются трижды", 0, 400, 18, "#e03131"),
], edges=[E("pv", "jn"), E("pe", "jn"), E("jn", "rs")])

# ---------- Superset steps ----------
D["ch04-dashboard-steps"] = dict(items=[
    N("s1", "SQL Lab\nзапрос к gold", 0, 0, "p", 260, 100),
    N("s2", "Chart\nтип, оси, метрика", 420, 0, "g", 260, 100),
    N("s3", "Сохранённый chart\nи dataset", 840, 0, "y", 260, 100),
    N("s4", "Дашборд\nперетащить и\nизменить размер", 1260, 0, "pu", 260, 110),
    N("s5", "Улучшения:\nфильтры, auto-refresh,\nтекстовые блоки", 1680, 0, "q", 300, 110),
], edges=[E("s1", "s2"), E("s2", "s3"), E("s3", "s4"), E("s4", "s5")])

if __name__ == "__main__":
    run_all(D)
