#!/usr/bin/env python3
"""Chapter 8 (streaming ETL and anomaly detection with Flink) diagrams. Usage: ch08_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main diagram, the whole login anomaly pipeline of the chapter
D["ch08-login-pipeline"] = dict(items=[
    N("app", "Веб и мобильные\nприложения OneShop", 0, 0, "n", 240, 110),
    N("t1", "Kafka topic\nlogin-events\n(сырые входы)", 340, 0, "y", 240, 110),
    N("j1", "Flink-задача 1\nобогащение:\nтип устройства, страна", 680, 0, "p", 260, 110),
    N("t2", "Kafka topic\nlogin-events-enriched", 1040, 0, "y", 260, 110),
    N("j2", "Flink-задача 2\nпоиск аномалий:\nновая страна за 7 дней", 1400, 0, "p", 280, 110),
    N("geo", "Таблица ip_geo\n(CSV: префикс IP,\nстрана, город)", 680, 230, "db", 260, 110),
    N("t3", "Kafka topic\nlogin-anomalies", 1400, 230, "y", 280, 110),
    N("alert", "Оповещение:\nпользователь или\nкоманда безопасности", 1400, 460, "g", 280, 110),
], edges=[E("app", "t1"), E("t1", "j1"), E("j1", "t2"), E("t2", "j2"),
          E("geo", "j1"), E("j2", "t3"), E("t3", "alert", dashed=True)])

# own: stateless vs stateful processing
D["ch08-stateless-stateful"] = dict(items=[
    T("Без состояния (stateless)", 0, -50, 22, "#e03131"),
    N("a1", "Событие", 0, 0, "n", 200, 90),
    N("a2", "Обработка:\nтолько это событие", 300, 0, "p", 260, 90),
    N("a3", "Результат", 660, 0, "g", 200, 90),
    T("С состоянием (stateful)", 0, 190, 22, "#2f9e44"),
    N("b1", "Событие", 0, 240, "n", 200, 90),
    N("b2", "Обработка:\nсобытие + память", 300, 240, "p", 260, 90),
    N("b3", "Результат", 660, 240, "g", 200, 90),
    N("st", "Состояние оператора:\nчто было раньше", 300, 430, "db", 260, 90),
    N("cp", "Checkpoint:\nкопия состояния\nдля восстановления", 660, 430, "y", 240, 100),
], edges=[E("a1", "a2"), E("a2", "a3"), E("b1", "b2"), E("b2", "b3"),
          E("b2", "st", head=True), E("st", "b2", dashed=True), E("st", "cp", dashed=True)])

# own: Flink cluster of the chapter (book: docker-compose services)
D["ch08-flink-cluster"] = dict(items=[
    N("cli", "Flink SQL client\nотправляет INSERT-запросы", 0, 0, "n", 260, 100),
    N("jm", "JobManager\nпланирует задачи,\nуправляет checkpoint", 380, 0, "p", 260, 110),
    N("tm", "TaskManager\n20 task slots:\nпараллельная работа", 760, 0, "g", 260, 110),
    N("zk", "ZooKeeper\nкоординация Kafka", 380, 230, "n", 260, 90),
    N("kf", "Kafka (1 broker)\n3 topic, по 1 partition", 760, 230, "y", 260, 90),
    N("ui", "Web UI :8081\nвидны запущенные\nзадачи", 0, 230, "n", 260, 100),
], edges=[E("cli", "jm"), E("jm", "tm"), E("tm", "kf", head=True), E("kf", "tm", dashed=True),
          E("zk", "kf"), E("jm", "ui", dashed=True)])

# own: how the new-country rule decides (book: LEFT JOIN with last 7 days, recent.country IS NULL)
D["ch08-new-country-rule"] = dict(items=[
    N("ev", "Событие входа:\nuser_1, страна DE", 0, 0, "n", 260, 100),
    N("q", "Состояние: был ли вход\nuser_1 из DE\nза последние 7 дней?", 380, 0, "db", 300, 100),
    N("yes", "Да:\nобычный вход,\nобновляем время", 800, -110, "g", 240, 100),
    N("no", "Нет:\nаномалия\nLogin from new country", 800, 110, "r", 260, 100),
    N("out", "Запись в topic\nlogin-anomalies", 1160, 110, "y", 240, 100),
    T("Нет записи за 7 дней = как будто это новая страна: старый вход «забывается» через неделю", 0, 300, 18, "#495057"),
], edges=[E("ev", "q"), E("q", "yes", label="да"), E("q", "no", label="нет"), E("no", "out")])

if __name__ == "__main__":
    run_all(D)
