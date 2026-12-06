#!/usr/bin/env python3
"""Chapter 10 (vector similarity search with Postgres and pgvector) diagrams. Usage: ch10_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# book Figure 10-1/10-2 (UI screenshots) -> own: whole search flow, load and query
D["ch10-search-pipeline"] = dict(items=[
    T("Загрузка: считаем embedding один раз для каждого отзыва", 0, -50, 20, "#495057"),
    N("rv", "Таблица reviews\nтекст отзыва", 0, 0, "n", 260, 100),
    N("m1", "Модель\nall-MiniLM-L6-v2", 380, 0, "p", 260, 100),
    N("db", "Postgres + pgvector\nreview_embedding\nvector(384)", 840, 0, "db", 280, 100),
    T("Запрос: тот же путь для текста поиска", 0, 200, 20, "#495057"),
    N("q", "Текст запроса\nв Streamlit", 0, 250, "n", 260, 100),
    N("m2", "Та же модель\nall-MiniLM-L6-v2", 380, 250, "p", 260, 100),
    N("op", "ORDER BY\nreview_embedding <=> запрос\nLIMIT N", 840, 250, "y", 280, 100),
    N("res", "N ближайших\nотзывов в таблице", 1240, 250, "g", 260, 100),
], edges=[E("rv", "m1"), E("m1", "db", label="вектор"), E("q", "m2"), E("m2", "op", label="вектор"),
          E("db", "op", dashed=True), E("op", "res")])

# own: embedding space, close meaning = close vectors
D["ch10-embedding-space"] = dict(items=[
    N("qr", "Запрос:\nпро сервис", 0, 130, "q", 220, 90),
    Z("Рядом: сервис", 360, 0, 360, 330),
    N("a1", "Оператор был вежлив\nи всё объяснил", 400, 60, "g", 280, 90),
    N("a2", "Поддержка быстро\nвернула деньги", 400, 200, "g", 280, 90),
    Z("Далеко: доставка", 820, 0, 360, 330),
    N("b1", "Курьер опоздал\nна три дня", 860, 60, "n", 280, 90),
    N("b2", "Посылка пришла\nвовремя", 860, 200, "n", 280, 90),
    Z("Далеко: товар", 1280, 0, 360, 330),
    N("c1", "Куртка тёплая\nи сидит хорошо", 1320, 60, "n", 280, 90),
    N("c2", "Экран пришёл\nразбитым", 1320, 200, "n", 280, 90),
    T("Похожие по смыслу тексты лежат рядом, хотя общих слов у них может не быть", 0, 370, 18, "#495057"),
], edges=[E("qr", "a1", dashed=True), E("qr", "a2", dashed=True)])

# own: keyword search vs vector search (book: ILIKE finds only exact words)
D["ch10-keyword-vs-vector"] = dict(items=[
    T("Поиск по ключевым словам", 0, -50, 22, "#e03131"),
    N("k1", "Запрос:\nhelpful and kind", 0, 0, "q", 240, 90),
    N("k2", "WHERE review\nILIKE '%helpful%'", 340, 0, "n", 280, 90),
    N("k3", "0 строк:\nв отзывах другие слова", 720, 0, "r", 280, 90),
    T("Поиск по близости (similarity search)", 0, 200, 22, "#2f9e44"),
    N("v1", "Запрос:\nhelpful and kind", 0, 250, "q", 240, 90),
    N("v2", "embedding запроса\n+ оператор <=>", 340, 250, "p", 280, 90),
    N("v3", "friendly, assistance,\nsupport team: всё\nпро хороший сервис", 720, 250, "g", 280, 110),
], edges=[E("k1", "k2"), E("k2", "k3"), E("v1", "v2"), E("v2", "v3")])

# book Summary: ways to automate embedding generation in production
D["ch10-embedding-automation"] = dict(items=[
    N("w1", "Airflow по расписанию:\nпакет новых отзывов", 0, 0, "y", 320, 90),
    N("w2", "Kafka или похожий поток:\nembedding в реальном времени", 0, 140, "y", 320, 90),
    N("w3", "Триггер в базе:\nновый отзыв в очередь", 0, 280, "y", 320, 90),
    N("w4", "CI/CD: обновление модели\nс обратной совместимостью", 0, 420, "y", 320, 90),
    N("gen", "Генерация\nembedding", 480, 190, "p", 240, 130),
    N("tb", "Колонка\nreview_embedding\nв Postgres", 880, 190, "db", 260, 130),
], edges=[E("w1", "gen"), E("w2", "gen"), E("w3", "gen"), E("w4", "gen"), E("gen", "tb")])

if __name__ == "__main__":
    run_all(D)
