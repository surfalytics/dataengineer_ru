#!/usr/bin/env python3
"""Chapter 7 (Kafka interaction patterns) diagrams. Usage: ch07_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- Карта паттернов главы: что Kafka делает хорошо, а что плохо ----------
D["ch07-pattern-map"] = dict(items=[
    T("Какие паттерны подходят Kafka", 0, -110, 24, "#1971c2"),
    Z("Хорошо подходит", 0, -40, 420, 640),
    N("g1", "Smart endpoints,\ndumb pipes", 45, 20, "g", 330, 80),
    N("g2", "Publish-subscribe", 45, 130, "g", 330, 80),
    N("g3", "CQRS", 45, 240, "g", 330, 80),
    N("g4", "Event sourcing\nсо snapshot", 45, 350, "g", 330, 80),
    N("g5", "Data mesh и\nKafka Connect", 45, 460, "g", 330, 80),
    Z("Подходит с оговорками", 500, -40, 420, 640),
    N("y1", "Service mesh:\nsidecar дублирует\nклиентскую библиотеку", 545, 20, "y", 330, 100),
    N("y2", "Распределённая транзакция:\nнет 2PC, нужен outbox", 545, 160, "y", 330, 100),
    N("y3", "Хранить все события:\nнужен tiered storage", 545, 300, "y", 330, 100),
    Z("Плохо подходит", 1000, -40, 420, 640),
    N("r1", "Request-response:\nнужны correlation ID,\nreply topic и таймауты", 1045, 20, "r", 330, 110),
    T("RabbitMQ, gRPC или HTTP\nсправятся с этим проще", 1045, 190, 18, "#e03131"),
], edges=[])

# ---------- Fig 7.14, 7.18-7.20: конвейер Kafka Connect ----------
D["ch07-connect-pipeline"] = dict(items=[
    T("Kafka Connect: данные идут через connector, SMT и converter", 0, -60, 24, "#1971c2"),
    N("src", "Внешняя БД\n(источник)", 0, 0, "n", 250, 100),
    N("sc", "Source connector\nопрашивает БД,\nделает ConnectRecord", 420, 0, "p", 280, 100),
    N("smt1", "SMT-цепочка\nCast, Filter, Rename", 870, 0, "pu", 280, 100),
    N("cv1", "Converter\nConnectRecord → Avro", 1320, 0, "y", 280, 100),
    N("sr", "Schema Registry\nсхема для обоих converter", 420, 220, "n", 280, 100),
    N("tp", "topic в Kafka\n(байты Avro)", 1320, 220, "g", 280, 100),
    N("dst", "Внешняя система\n(приёмник)", 0, 440, "n", 250, 100),
    N("kc", "Sink connector\nзаписывает в приёмник", 420, 440, "p", 280, 100),
    N("smt2", "SMT-цепочка\nCast, Filter, Rename", 870, 440, "pu", 280, 100),
    N("cv2", "Converter\nAvro → ConnectRecord", 1320, 440, "y", 280, 100),
    T("Внутренние topic Connect: connect-configs, connect-offsets, connect-statuses", 0, 600, 18, "#495057"),
], edges=[E("src", "sc", "poll"), E("sc", "smt1"), E("smt1", "cv1"), E("cv1", "tp"),
          E("tp", "cv2"), E("cv2", "smt2"), E("smt2", "kc"), E("kc", "dst", "запись"),
          E("sr", "tp", dashed=True)])

# ---------- Fig 7.24-7.25: транзакция read-process-write ----------
D["ch07-transaction"] = dict(items=[
    T("Транзакция Kafka: чтение, обработка и запись как одно целое", 0, -120, 24, "#1971c2"),
    N("ord", "topic ORDERS\n1. читаем заказ", 0, 175, "g", 260, 100),
    N("svc", "OrderService\n2. обрабатывает заказ", 420, 175, "p", 280, 100),
    Z("Одна транзакция: всё записано или ничего", 850, -70, 460, 640),
    N("o1", "3a. topic SHIPMENTS", 950, 0, "g", 260, 80),
    N("o2", "3b. topic BILLING", 950, 130, "g", 260, 80),
    N("o3", "3c. topic INVENTORY", 950, 260, "g", 260, 80),
    N("o4", "4. __consumer_offsets\nпозиция чтения заказа", 950, 390, "y", 260, 90),
    T("Сбой до commit: события не видны consumer с read_committed,\nзаказ читается и обрабатывается заново", 0, 560, 18, "#e03131"),
], edges=[E("ord", "svc"), E("svc", "o1"), E("svc", "o2"), E("svc", "o3"), E("svc", "o4")])

# ---------- Fig 7.28: transactional outbox ----------
D["ch07-outbox"] = dict(items=[
    T("Transactional outbox: событие рождается в той же транзакции, что и данные", 0, -90, 24, "#1971c2"),
    N("svc", "ProfileService", 0, 130, "p", 250, 100),
    Z("Одна транзакция базы", 420, -40, 330, 400),
    N("tp", "таблица profiles\nновые данные профиля", 450, 20, "g", 270, 100),
    N("ob", "таблица outbox\nсобытие для Kafka", 450, 230, "y", 270, 100),
    N("rl", "Message relay\n(процесс или connector)", 950, 230, "pu", 280, 100),
    N("kf", "topic PROFILES\nв Kafka", 1450, 230, "g", 260, 100),
    T("Relay шлёт событие и потом помечает строку: между этими шагами возможен сбой.\nПоэтому в topic бывают дубли, и consumer обязан обрабатывать их идемпотентно.", 0, 420, 18, "#e03131"),
], edges=[E("svc", "tp", "1. сохраняет"), E("svc", "ob", "2. вставляет"),
          E("ob", "rl", "3. читает новые"), E("rl", "kf", "4. отправляет")])

if __name__ == "__main__":
    run_all(D)
