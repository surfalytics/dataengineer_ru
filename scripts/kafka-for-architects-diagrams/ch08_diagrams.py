#!/usr/bin/env python3
"""Chapter 8 (Designing streaming applications) diagrams. Usage: ch08_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- Fig 8.5, 8.10, 8.11 + changelog: instances, tasks, state store ----------
D["ch08-streams-tasks"] = dict(items=[
    T("Kafka Streams: партиция входа, task, state store и changelog topic", 0, -60, 24, "#1971c2"),
    Z("Instance 1 (group.id = OrdersApp)", -40, 170, 840, 480),
    Z("Instance 2 (тот же group.id)", 810, 170, 440, 480),
    N("p0", "Входной topic\nпартиция 0", 0, 0, "g", 320, 90),
    N("p1", "Входной topic\nпартиция 1", 440, 0, "g", 320, 90),
    N("p2", "Входной topic\nпартиция 2", 880, 0, "g", 320, 90),
    N("t0", "Task 0\nтопология + store", 0, 230, "pu", 320, 100),
    N("t1", "Task 1\nтопология + store", 440, 230, "pu", 320, 100),
    N("t2", "Task 2\nтопология + store", 880, 230, "pu", 320, 100),
    N("s0", "State store 0\n(RocksDB на диске)", 0, 420, "y", 320, 90),
    N("s1", "State store 1\n(RocksDB на диске)", 440, 420, "y", 320, 90),
    N("s2", "State store 2\n(RocksDB на диске)", 880, 420, "y", 320, 90),
    N("c0", "Changelog, партиция 0\n(compacted topic)", 0, 720, "n", 320, 90),
    N("c1", "Changelog, партиция 1\n(compacted topic)", 440, 720, "n", 320, 90),
    N("c2", "Changelog, партиция 2\n(compacted topic)", 880, 720, "n", 320, 90),
], edges=[E("p0", "t0"), E("p1", "t1"), E("p2", "t2"),
          E("t0", "s0"), E("t1", "s1"), E("t2", "s2"),
          E("s0", "c0", "бэкап", dashed=True), E("s1", "c1", "бэкап", dashed=True),
          E("s2", "c2", "бэкап", dashed=True)])

# ---------- Fig 8.12: типы окон ----------
D["ch08-windows"] = dict(items=[
    T("Окна по времени: события с метками 1, 2, 4, 6, 9, 10, 13", 0, -60, 24, "#1971c2"),
    T("Tumbling, размер 5: окна не пересекаются, событие в одном окне", 0, 0, 20, "#495057"),
    N("tw1", "[0; 5)\n3 события", 0, 50, "p", 300, 80),
    N("tw2", "[5; 10)\n2 события", 310, 50, "p", 300, 80),
    N("tw3", "[10; 15)\n2 события", 620, 50, "p", 300, 80),
    T("Hopping, размер 5, шаг 3: окна пересекаются, событие в нескольких окнах", 0, 200, 20, "#495057"),
    N("hw1", "[0; 5)", 0, 250, "pu", 300, 60),
    N("hw2", "[3; 8)", 180, 330, "pu", 300, 60),
    N("hw3", "[6; 11)", 360, 410, "pu", 300, 60),
    N("hw4", "[9; 14)", 540, 490, "pu", 300, 60),
    T("Session, пауза 2: размер зависит от активности", 0, 610, 20, "#495057"),
    N("sw1", "Сессия 1\nсобытия 1, 2, 4, 6", 0, 660, "g", 380, 80),
    N("sw2", "Сессия 2\nсобытия 9, 10", 480, 660, "g", 260, 80),
    N("sw3", "Сессия 3\nсобытие 13", 840, 660, "g", 260, 80),
    T("Закрыты паузой больше 2", 400, 760, 18, "#e03131"),
], edges=[])

# ---------- Fig 8.13, 8.14: copartitioning и selectKey ----------
D["ch08-join-rekey"] = dict(items=[
    T("Join заказов и платежей: ключ должен совпасть, партиций поровну", 0, -60, 24, "#1971c2"),
    N("orders", "Orders\nключ: orderId\n3 партиции", 0, 0, "g", 280, 110),
    N("payments", "Payments\nключ: paymentId\n3 партиции", 0, 260, "y", 280, 110),
    N("repart", "Repartition topic\nPayments с ключом orderId\n3 партиции", 450, 260, "pu", 320, 110),
    N("join", "Join с окном по времени\nstate store ждёт вторую\nполовину пары", 940, 130, "p", 340, 120),
    N("out", "EnrichedOrders", 1450, 130, "g", 240, 110),
    T("selectKey: новый ключ orderId", 270, 220, 18, "#e03131"),
    T("Одинаковое число партиций и одинаковое правило ключа:\nпартиции с одним индексом попадают в один task", 0, 460, 20, "#2f9e44"),
], edges=[E("orders", "join"), E("payments", "repart", "selectKey"),
          E("repart", "join"), E("join", "out")])

# ---------- Fig 8.15: CustomerJoinService ----------
D["ch08-customer360"] = dict(items=[
    T("CustomerJoinService: join двух таблиц, обновление любой даёт результат", 0, -60, 24, "#1971c2"),
    N("tr", "Transactions", 0, 0, "g", 260, 90),
    N("rk", "selectKey:\nключ customerId\n(repartition topic)", 340, 0, "pu", 280, 110),
    N("ag", "aggregate по ключу\nstate store + changelog\n= таблица транзакций", 700, 0, "y", 300, 110),
    N("pr", "Profiles", 0, 250, "g", 260, 90),
    N("pt", "Profiles как KTable\nstate store + changelog", 340, 250, "y", 280, 110),
    N("jn", "Table-table join\nбез окна", 1100, 125, "p", 280, 100),
    N("out", "Customer360-enriched\n(compacted topic)", 1480, 125, "g", 300, 100),
], edges=[E("tr", "rk"), E("rk", "ag"), E("ag", "jn", "таблица"),
          E("pr", "pt"), E("pt", "jn", "таблица"), E("jn", "out")])

if __name__ == "__main__":
    run_all(D)
