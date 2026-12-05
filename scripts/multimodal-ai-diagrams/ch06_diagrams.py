#!/usr/bin/env python3
"""Data Engineering for Multimodal AI, chapter 6 (storage and retrieval) diagrams.
Usage: python3 scripts/multimodal-ai-diagrams/ch06_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 6-1: four layers of the TelMo stack. Main diagram.
D["ch06-telmo-layers"] = dict(items=[
    N("app", "4. Приложения: оптимизация качества, разбор жалоб,\nэнергоэффективность, прогноз отказов", 0, 0, "pu", 1000, 100),
    N("ai", "3. AI-сервисы: фабрика агентов, библиотека LLM,\nсемантические модели, digital twin сети", 0, 180, "g", 1000, 100),
    N("di", "2. Data intelligence: приём и очистка, governance и доступ по modality,\nединое хранение, каталог метаданных и lineage", 0, 360, "y", 1000, 110),
    N("inf", "1. Инфраструктура: уровни хранения (tiering), очереди сообщений, вычисления;\nхранилище рядом с GPU", 0, 550, "p", 1000, 110),
    N("fb", "Обратная связь:\nправки, решения,\nрезультаты inference\nвозвращаются вниз\nкак новые данные", 1120, 180, "q", 300, 160),
], edges=[E("inf", "di"), E("di", "ai"), E("ai", "app"), E("app", "fb", "данные", dashed=True), E("fb", "inf", "вниз", dashed=True)])

# Fig 6-2, 6-3: vector retrieval loop.
D["ch06-vector-loop"] = dict(items=[
    N("in", "Вход агента:\nтекст жалобы\nили изображение", 0, 0, "p", 260, 110),
    N("emb", "Encoder:\nembedding запроса", 340, 0, "p", 260, 110),
    N("idx", "Векторный индекс\nHNSW / IVF / PQ\n(ANN-поиск)", 680, 0, "g", 280, 110),
    N("topk", "top-k записей\nс метаданными:\nзона, время, решение", 1040, 0, "y", 280, 110),
    N("rr", "Фильтр и reranking:\nвремя, регион,\nуверенность", 1040, 220, "q", 280, 110),
    N("out", "LLM-агент:\nсводка и\nследующее действие", 680, 220, "pu", 280, 110),
], edges=[E("in", "emb"), E("emb", "idx"), E("idx", "topk"), E("topk", "rr"), E("rr", "out")])

# Fig 6-4, 6-5: multi-hop graph traversal.
D["ch06-graph-traversal"] = dict(items=[
    N("alert", "Шаг 1. Аларм:\nдеградация сигнала\nна вышке A3", 0, 200, "r", 280, 110),
    N("tower", "Узел-якорь:\nвышка A3", 400, 200, "y", 240, 110),
    N("f1", "Прошлый отказ\n(вызван софтом)", 800, 0, "p", 260, 90),
    N("f2", "Визит техника\n3 дня назад", 800, 150, "p", 260, 90),
    N("f3", "Соседняя вышка A4:\nпохожая проблема", 800, 300, "p", 260, 90),
    N("f4", "Осмотр дроном:\nпроблема антенны", 800, 450, "p", 260, 90),
    N("sub", "Шаг 3. Подграф:\nсвязанный контекст", 1200, 200, "g", 280, 110),
    N("rca", "Агент анализа\nпервопричины:\nгипотеза и действие", 1200, 400, "pu", 280, 110),
], edges=[E("alert", "tower"), E("tower", "f1", "вызвано"), E("tower", "f2", "решено"), E("tower", "f3", "рядом с"),
          E("tower", "f4", "описано в"), E("f1", "sub"), E("f2", "sub"), E("f3", "sub"), E("sub", "rca")])

# Fig 6-6, 6-7: hybrid retrieval.
D["ch06-hybrid-retrieval"] = dict(items=[
    N("q", "Запрос:\nтекст, голос или промпт\n+ текущий лог-аларм", 0, 170, "p", 280, 120),
    N("proc", "Гибридный процессор запроса:\nembedding запроса", 400, 170, "y", 300, 120),
    N("vec", "Векторный поиск (ANN):\ntop-k похожих инцидентов", 840, 20, "g", 320, 110),
    N("flt", "SQL-фильтр по метаданным:\nZone 14, 30 дней, 5G-антенны", 840, 320, "g", 320, 110),
    N("fus", "Fusion и reranking:\nLLM-реранкер или правило", 840, 170, "q", 320, 100),
    N("res", "Контекст-пакет:\nлучшие совпадения\nи сводка", 1280, 170, "pu", 280, 120),
], edges=[E("q", "proc"), E("proc", "vec"), E("proc", "flt"), E("vec", "fus"), E("flt", "fus"), E("fus", "res")])

# Fig 6-8, 6-11: three cache zones, edge first.
D["ch06-cache-tiers"] = dict(items=[
    N("ag", "Агент на краю\n(вышка A3)", 0, 230, "pu", 240, 120),
    N("edge", "1. Edge cache (рядом с агентом)\nembedding логов за 72 ч, KPI, готовые ответы\nTTL минуты, быстрее 1 мс", 380, 0, "g", 520, 120),
    N("hot", "2. Cloud hot cache (память)\nответы LLM, результаты поиска, пары RAG\nобщий для зон", 380, 240, "y", 520, 120),
    N("per", "3. Persistent cache (object storage)\nвидео, embedding снимков, архив осмотров\nTTL дни и недели", 380, 480, "p", 520, 120),
    N("cloud", "Облако:\nпереобучение\nи аудит", 1100, 240, "q", 260, 120),
], edges=[E("ag", "edge", "1-й"), E("edge", "hot", "промах", dashed=True), E("hot", "per", "промах", dashed=True),
          E("hot", "cloud", "метрики", dashed=True)])

if __name__ == "__main__":
    run_all(D)
