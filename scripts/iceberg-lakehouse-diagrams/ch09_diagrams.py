#!/usr/bin/env python3
"""Chapter 9 (consumption layer) diagrams. Usage: ch09_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main map of the chapter - from tables to consumers through open interfaces
D["ch09-consumption-map"] = dict(items=[
    N("sem", "semantic layer:\nобщие метрики и определения", 300, -160, "pu", 260, 100),
    N("ice", "Таблицы Iceberg\n(одна копия данных)", 0, 130, "db", 240, 110),
    N("eng", "Движок запросов\nи слой federation:\nправа, кэш, отсечение", 300, 130, "p", 260, 110),
    N("jdbc", "JDBC / ODBC", 660, 0, "y", 260, 90),
    N("flight", "Arrow Flight / ADBC", 660, 130, "y", 260, 90),
    N("mcp", "MCP-сервер", 660, 260, "y", 260, 90),
    N("bi", "BI и дашборды:\nSuperset, Tableau, Power BI", 1040, 0, "g", 320, 90),
    N("nb", "Ноутбуки и ML:\nJupyter, MLflow, PyTorch", 1040, 130, "g", 320, 90),
    N("ai", "AI-агенты и LLM", 1040, 260, "g", 320, 90),
    T("Права доступа, маскирование и аудит задаёт каталог: все пути потребления наследуют их", 0, 410, 18, "#868e96"),
], edges=[E("ice", "eng"), E("sem", "eng", dashed=True),
          E("eng", "jdbc"), E("eng", "flight"), E("eng", "mcp"),
          E("jdbc", "bi"), E("flight", "nb"), E("mcp", "ai")])

# Fig 9.1: silos before, one copy after
D["ch09-silos-vs-lakehouse"] = dict(items=[
    Z("Раньше: копии в каждом отделе", -20, -60, 640, 440),
    N("src1", "Источники\nданных", 0, 130, "n", 200, 90),
    N("w1", "Хранилище отдела\nПродажи", 340, 0, "r", 240, 90),
    N("w2", "Хранилище отдела\nМаркетинг", 340, 130, "r", 240, 90),
    N("w3", "Хранилище отдела\nФинансы", 340, 260, "r", 240, 90),
    Z("Lakehouse: данные хранятся один раз", 880, -60, 1220, 440),
    N("src2", "Источники\nданных", 900, 130, "n", 200, 90),
    N("ice", "Таблицы Iceberg\n(одна копия)", 1180, 130, "db", 240, 90),
    N("sem", "semantic layer\nи единые права", 1500, 130, "pu", 240, 90),
    N("c1", "BI", 1820, 0, "g", 240, 90),
    N("c2", "Ноутбуки", 1820, 130, "g", 240, 90),
    N("c3", "ML и AI-агенты", 1820, 260, "g", 240, 90),
], edges=[E("src1", "w1", "ETL"), E("src1", "w2", "ETL"), E("src1", "w3", "ETL"),
          E("src2", "ice"), E("ice", "sem"),
          E("sem", "c1"), E("sem", "c2"), E("sem", "c3")])

# Fig 9.3: JDBC rows vs Arrow Flight columns
D["ch09-jdbc-vs-flight"] = dict(items=[
    T("JDBC / ODBC: данные идут строка за строкой", 0, -50, 22, "#1971c2"),
    N("a1", "Движок\nзапросов", 0, 0, "db", 240, 90),
    N("m1", "Строки по одной:\n(1, Анна, 10)\n(2, Олег, 20)\n(3, Мира, 30)", 400, -20, "r", 300, 130),
    N("b1", "BI-инструмент,\nприложение", 860, 0, "p", 240, 90),
    T("Arrow Flight: колонки пачками", 0, 190, 22, "#2f9e44"),
    N("a2", "Движок\nзапросов", 0, 250, "db", 240, 90),
    N("m2", "Колонки целиком:\nid: 1, 2, 3\nимя: Анна, Олег, Мира\nсумма: 10, 20, 30", 400, 230, "g", 300, 130),
    N("b2", "Ноутбук, ML,\nAI-платформа", 860, 250, "p", 240, 90),
], edges=[E("a1", "m1", "JDBC"), E("m1", "b1"), E("a2", "m2", "Flight"), E("m2", "b2")])

# Fig 9.4: natural language question through MCP
D["ch09-mcp-flow"] = dict(items=[
    N("q", "Вопрос на\nестественном\nязыке", 0, 100, "n", 220, 110),
    N("llm", "LLM", 340, 100, "p", 200, 110),
    N("mcp", "MCP-сервер", 660, 100, "y", 220, 110),
    N("sem", "semantic layer:\nопределения метрик", 1020, 0, "pu", 320, 90),
    N("eng", "Движок запросов\n(federation)", 1020, 200, "p", 320, 90),
    N("ice", "Таблицы\nIceberg", 1460, 200, "db", 240, 90),
    T("Ответ возвращается тем же путём: LLM получает структурированный результат и объясняет его", 0, 340, 18, "#868e96"),
], edges=[E("q", "llm"), E("llm", "mcp", "вызов"), E("mcp", "sem", "контекст"),
          E("mcp", "eng", "запрос"), E("eng", "ice")])

if __name__ == "__main__":
    run_all(D)
