#!/usr/bin/env python3
"""Глава 5 (Trino): диаграммы. Usage: python3 scripts/trino-diagrams/ch05_diagrams.py [name ...]"""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"

# ---------- Наш рисунок: кластер из coordinator и worker ----------
D["ch05-cluster-roles"] = dict(items=[
    N("cl", "Клиенты\nCLI, JDBC, Web UI", 0, 160, "y", 240, 100),
    Z("Кластер Trino", 340, -60, 900, 520),
    N("co", "coordinator\ncoordinator=true\ninclude-coordinator=false", 380, 150, "g", 320, 120),
    N("w1", "worker 1\ncoordinator=false", 880, 0, "p", 320, 90),
    N("w2", "worker 2\ncoordinator=false", 880, 150, "p", 320, 90),
    N("w3", "worker 3\ncoordinator=false", 880, 300, "p", 320, 90),
    T("Во всех файлах config.properties discovery.uri указывает на coordinator", 380, 520, 18, GRAY),
], edges=[E("cl", "co", "запрос"), E("co", "w1", "task"), E("co", "w2", "task"), E("co", "w3", "task")])

# ---------- Наш рисунок: какой файл за что отвечает ----------
D["ch05-config-files"] = dict(items=[
    N("etc", "каталог etc/", 0, 220, "y", 220, 90),
    N("c1", "config.properties\nроль узла, порт, discovery.uri", 380, -40, "p", 420, 90),
    N("c2", "node.properties\nимя среды, node.id, каталог данных", 380, 100, "p", 420, 90),
    N("c3", "jvm.config\nпамять и ключи JVM", 380, 240, "p", 420, 90),
    N("c4", "log.properties\nуровни логов по пакетам", 380, 380, "p", 420, 90),
    N("c5", "catalog/*.properties\nисточники данных (главы 6 и 7)", 380, 520, "db", 420, 90),
], edges=[E("etc", "c1"), E("etc", "c2"), E("etc", "c3"), E("etc", "c4"), E("etc", "c5")])

# ---------- Наш рисунок: цикл подбора размера кластера ----------
D["ch05-sizing-loop"] = dict(items=[
    N("s1", "1. Оценить размер по прикидке и железу", 0, 0, "p", 320, 100),
    N("s2", "2. Убедиться, что кластер можно масштабировать", 440, 0, "p", 320, 100),
    N("s3", "3. Запустить и наращивать нагрузку", 880, 0, "p", 320, 100),
    N("s5", "5. Изменить размер и настройки", 0, 220, "y", 320, 100),
    N("s4", "4. Следить за загрузкой и скоростью", 440, 220, "g", 320, 100),
], edges=[E("s1", "s2"), E("s2", "s3"), E("s3", "s4"), E("s4", "s5"), E("s5", "s1")])

if __name__ == "__main__":
    run_all(D)
