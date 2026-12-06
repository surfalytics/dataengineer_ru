#!/usr/bin/env python3
"""Глава 9 (рекомендации на Spark MLlib). Usage: ch09_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- main: from silver tables to the API ----------
D["ch09-pipeline"] = dict(items=[
    N("si", "Слой silver\npurchases_enriched,\npageviews_by_items", 0, 0, "pu", 300, 120),
    N("fe", "Конвейер признаков\ncompute_features.py\n(Spark)", 460, 0, "g", 300, 120),
    N("go", "Слой gold\nals_training_input", 920, 0, "y", 300, 120),
    N("tr", "Обучение ALS\ntrain_and_serve_als.py\n(Spark MLlib)", 1380, 0, "g", 320, 120),
    N("pg", "Postgres:\nuser_recommendations\nтоп-5 для каждого", 1380, 260, "p", 320, 120),
    N("fl", "Flask API\n/recommend/<user_id>", 920, 260, "g", 300, 120),
    N("fr", "Frontend OneShop\nпоказывает товары", 460, 260, "p", 300, 120),
], edges=[E("si", "fe"), E("fe", "go", "признаки"), E("go", "tr"), E("tr", "pg", "JDBC"), E("pg", "fl", "SELECT"), E("fl", "fr", "JSON")])

# ---------- feature engineering steps ----------
D["ch09-features"] = dict(items=[
    N("pv", "pageviews_by_items\nuser_id, item_id", 0, 0, "pu", 300, 100),
    N("cv", "Считаем просмотры\nview_count", 440, 0, "g", 280, 100),
    N("pu", "purchases_enriched\nuser_id, item_id", 0, 200, "pu", 300, 100),
    N("cp", "Считаем покупки\npurchase_count", 440, 200, "g", 280, 100),
    N("jo", "Outer join по паре\nuser_id + item_id,\nпропуски → 0 (coalesce)", 880, 90, "y", 320, 120),
    N("sc", "interaction_score =\nview_count × 1\n+ purchase_count × 3", 1340, 90, "q", 320, 120),
    N("ix", "StringIndexer:\nid → числа 0, 1, 2…\n(user_idx, item_idx)", 1340, 330, "g", 320, 120),
    N("gd", "gold.als_training_input\n+ interaction_type,\nfeature_ts, feature_version", 880, 330, "y", 320, 120),
], edges=[E("pv", "cv"), E("pu", "cp"), E("cv", "jo"), E("cp", "jo"), E("jo", "sc"), E("sc", "ix"), E("ix", "gd", "запись")])

# ---------- two separate pipelines ----------
D["ch09-two-pipelines"] = dict(items=[
    N("a", "Конвейер признаков", 0, 0, "g", 300, 100),
    N("g", "gold.als_training_input\nфильтр по feature_version", 440, 0, "y", 340, 100),
    N("b", "Конвейер обучения", 920, 0, "g", 300, 100),
    N("ta", "Например, раз в день", 0, 160, "q", 300, 70),
    N("tb", "Например, раз в неделю", 920, 160, "q", 300, 70),
    N("m2", "Другая модель может\nвзять те же признаки", 440, 160, "p", 340, 90),
    T("Каждый конвейер обновляют и запускают отдельно, а версия признаков связывает их", 0, 330, 18, "#2f9e44"),
], edges=[E("a", "g"), E("g", "b")])

if __name__ == "__main__":
    run_all(D)
