#!/usr/bin/env python3
"""Глава 3 (Trino): диаграммы. Usage: python3 scripts/trino-diagrams/ch03_diagrams.py [name ...]"""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"

# ---------- Клиенты Trino ----------
D["ch03-clients"] = dict(items=[
    Z("Клиенты", -20, -60, 340, 640),
    N("cli", "Trino CLI\nтерминал, скрипты", 0, 0, "p", 300, 80),
    N("jdbc", "JDBC-драйвер\nDBeaver, SQuirreL, BI-инструменты", 0, 120, "p", 300, 80),
    N("odbc", "ODBC-драйвер (платный)\nPower BI, Tableau, Excel", 0, 240, "p", 300, 80),
    N("lib", "Клиентские библиотеки\nPython, Go и другие", 0, 360, "p", 300, 80),
    N("web", "Web UI\nбраузер, мониторинг", 0, 480, "y", 300, 80),
    Z("Trino", 500, -60, 320, 640),
    N("trino", "coordinator\nHTTP, порт 8080\nпринимает SQL", 520, 200, "g", 280, 160),
    Z("Источники", 1000, -60, 300, 640),
    N("src", "catalog\nбаза, объектное хранилище,\nтестовые данные", 1020, 200, "db", 260, 160),
], edges=[E("cli", "trino"), E("jdbc", "trino"), E("odbc", "trino"), E("lib", "trino"), E("web", "trino"),
          E("trino", "src")])

# ---------- Шаги подключения через JDBC ----------
D["ch03-jdbc-steps"] = dict(items=[
    N("s1", "1. Скачать JAR\nдрайвера", 0, 0, "p", 320, 80),
    N("s2", "2. Положить в classpath\nприложения, перезапустить", 0, 140, "p", 320, 80),
    N("s3", "3. Зарегистрировать драйвер\nкласс io.trino.jdbc.TrinoDriver", 0, 280, "p", 320, 80),
    N("s4", "4. Настроить подключение\njdbc:trino://host:port/catalog/schema", 0, 420, "p", 320, 80),
    N("s5", "5. Подключиться\nи писать SQL", 0, 560, "g", 320, 80),
    T("Обязательны только класс, JDBC URL и JAR в classpath.", 400, 300, 20, GRAY),
], edges=[E("s1", "s2"), E("s2", "s3"), E("s3", "s4"), E("s4", "s5")])

# ---------- Имена в Trino ----------
D["ch03-names"] = dict(items=[
    N("conn", "connector\nадаптер к источнику", 0, 0, "p", 260, 90),
    N("cat", "catalog\nconnector + настройки подключения", 380, 0, "y", 300, 90),
    N("sch", "schema\nгруппа таблиц", 800, 0, "g", 260, 90),
    N("tab", "table\nстроки, столбцы с типами", 1180, 0, "db", 280, 90),
    T("Полное имя таблицы: catalog.schema.table, например tpch.tiny.region.", 0, 160, 20, GRAY),
], edges=[E("conn", "cat"), E("cat", "sch"), E("sch", "tab")])

if __name__ == "__main__":
    run_all(D)
