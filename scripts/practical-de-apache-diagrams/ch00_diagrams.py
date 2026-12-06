#!/usr/bin/env python3
"""Карта книги (обзор). Usage: ch00_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

D["ch00-book-map"] = dict(items=[
    Z("Введение", -20, -60, 340, 340),
    Z("Часть 1. Основы: batch", 380, -60, 340, 620),
    Z("Часть 2. Потоки и real-time", 780, -60, 340, 480),
    Z("Часть 3. Данные для AI и ML", 1180, -60, 340, 340),
    N("c1", "1. Основы\ndata engineering", 0, 20, "n", 300),
    N("c2", "2. Строим lakehouse\nIceberg, Spark", 400, 20, "p", 300),
    N("c3", "3. Пакетный ETL\nна Spark", 400, 160, "p", 300),
    N("c4", "4. Визуализация\nв Superset", 400, 300, "p", 300),
    N("c5", "5. Оркестрация\nв Airflow", 400, 440, "p", 300),
    N("c6", "6. CDC на Kafka\nи Debezium", 800, 20, "y", 300),
    N("c7", "7. Дашборд реального\nвремени на ClickHouse", 800, 160, "y", 300),
    N("c8", "8. Потоковый ETL\nи аномалии на Flink", 800, 300, "y", 300),
    N("c9", "9. Рекомендации\nна Spark MLlib", 1200, 20, "pu", 300),
    N("c10", "10. Векторный поиск\nв pgvector", 1200, 160, "pu", 300),
], edges=[E("c1", "c2"), E("c2", "c3"), E("c3", "c4"), E("c4", "c5"),
          E("c6", "c7"), E("c7", "c8"), E("c9", "c10")])

if __name__ == "__main__":
    run_all(D)
