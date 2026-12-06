#!/usr/bin/env python3
"""Chapter 8 (federation layer) diagrams. Usage: ch08_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 8.1 + 8.2 + 8.3: sources -> federation layer (engine, semantic layer, interfaces) -> BI / AI
D["ch08-federation-overview"] = dict(items=[
    N("lh", "Lakehouse на Iceberg\nбольшая часть\nзапросов (90%+)", 0, 0, "db", 300, 110),
    N("saas", "SaaS и маркетплейсы\nSalesforce, данные\nSnowflake и AWS", 340, 0, "n", 300, 110),
    N("ops", "Операционные БД\nи хранилища\nданных", 680, 0, "n", 300, 110),
    N("lake", "Другие data lake\nи каталоги\nlakehouse", 1020, 0, "n", 300, 110),
    Z("Слой federation", -20, 210, 1360, 400),
    N("eng", "Движок federated-запросов\nконнекторы, pushdown,\nрезультат без копирования", 0, 290, "p", 380, 120),
    N("sem", "Semantic layer\nединые метрики, views,\nуправление доступом", 450, 290, "pu", 380, 120),
    N("api", "Интерфейсы доступа\nJDBC/ODBC, REST,\nArrow Flight/ADBC, MCP", 900, 290, "y", 380, 120),
    N("bi", "BI и дашборды", 250, 720, "g", 320, 90),
    N("ai", "AI-агенты и ML", 770, 720, "g", 320, 90),
], edges=[E("lh", "eng"), E("saas", "eng"), E("ops", "sem"), E("lake", "api"),
          E("eng", "sem"), E("sem", "api"),
          E("api", "bi"), E("api", "ai")])

# Fig 8.4 + 8.5: interfaces and MCP
D["ch08-interfaces"] = dict(items=[
    T("Интерфейсы слоя federation", 0, -50, 22, "#1971c2"),
    N("fed", "Слой federation\nданные из всех\nисточников", 0, 140, "p", 300, 150),
    N("jdbc", "JDBC / ODBC", 480, 0, "y", 280, 80),
    N("rest", "REST API", 480, 130, "y", 280, 80),
    N("flight", "Arrow Flight / ADBC", 480, 260, "y", 280, 80),
    N("mcp", "MCP\nметаданные, семантика,\nполитики доступа", 480, 390, "pu", 280, 110),
    N("bi", "BI: Tableau,\nPower BI, Looker", 940, 0, "g", 300, 80),
    N("app", "Свои приложения\nи скрипты", 940, 130, "g", 300, 80),
    N("nb", "Notebooks и\nбыстрая выгрузка\nбольших данных", 940, 250, "g", 300, 100),
    N("agent", "AI-агенты\nпо разным задачам", 940, 400, "g", 300, 90),
], edges=[E("fed", "jdbc"), E("fed", "rest"), E("fed", "flight"), E("fed", "mcp"),
          E("jdbc", "bi"), E("rest", "app"), E("flight", "nb"), E("mcp", "agent")])

# Fig 8.7 + 8.10: Dremio vs Trino architecture
D["ch08-dremio-trino-architecture"] = dict(items=[
    T("Dremio", 0, -50, 24, "#1971c2"),
    T("Trino", 760, -50, 24, "#9c36b5"),
    N("dm", "Главный coordinator\nпланирование, метаданные,\nуправление кластером", 150, 0, "p", 340, 110),
    N("lb", "Балансировщик", 150, 190, "n", 340, 70),
    N("c1", "Scale-out\ncoordinator", 0, 330, "p", 240, 90),
    N("c2", "Scale-out\ncoordinator", 300, 330, "p", 240, 90),
    N("e1", "Executor\nкластер для BI", 0, 500, "g", 240, 90),
    N("e2", "Executor\nкластер для ETL", 300, 500, "g", 240, 90),
    N("tc", "Coordinator\nразбор и планирование", 860, 0, "pu", 340, 110),
    N("w1", "Worker", 760, 330, "g", 200, 80),
    N("w2", "Worker", 1000, 330, "g", 200, 80),
    N("w3", "Worker\n(можно добавлять)", 1240, 330, "g", 240, 80),
], edges=[E("dm", "lb"), E("lb", "c1"), E("lb", "c2"), E("c1", "e1"), E("c2", "e2"),
          E("tc", "w1"), E("tc", "w2"), E("tc", "w3")])

# Fig 8.8: aggregation reflection
D["ch08-reflection"] = dict(items=[
    N("bi", "BI-инструмент\nSELECT department,\nAVG, MAX, SUM\nFROM orders", 0, 0, "n", 300, 140),
    N("pl", "Планировщик Dremio\nищет подходящий\nreflection", 420, 0, "p", 300, 140),
    N("ref", "Aggregation reflection\nAVG, MAX, SUM по order_total\nв разрезе department", 900, -20, "g", 380, 140),
    N("tab", "Таблица\niceberg.store.orders", 900, 260, "db", 380, 100),
], edges=[E("bi", "pl"), E("pl", "ref", "подходит"),
          E("pl", "tab", "иначе", dashed=True)])

if __name__ == "__main__":
    run_all(D)
