#!/usr/bin/env python3
"""Chapter 1 (Getting to know Kafka as an architect) diagrams. Usage: ch01_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- Fig 1.1 + 1.2 + 1.5: запрос-ответ против событий ----------
D["ch01-request-vs-events"] = dict(items=[
    T("Два стиля общения сервисов", 0, -60, 24, "#1971c2"),
    Z("Request-response: OrderService спрашивает сам", -20, 0, 1180, 190),
    N("os1", "OrderService", 0, 50, "p", 260, 90),
    N("cs1", "CustomerService", 880, 50, "p", 260, 90),
    Z("Event-driven: CustomerService сообщает об изменении, остальные подписаны", -20, 300, 1480, 520),
    N("cs2", "CustomerService\nадрес изменился", 0, 480, "pu", 280, 100),
    N("ch", "Канал событий\n(topic в Kafka)\nсобытие: новый адрес", 460, 480, "y", 300, 120),
    N("os2", "OrderService\nхранит копию адреса", 960, 350, "g", 320, 90),
    N("bs", "BillingService", 960, 490, "g", 320, 90),
    N("as", "AnalyticalService", 960, 630, "g", 320, 90),
], edges=[E("os1", "cs1", "запрос: ID клиента"), E("cs1", "os1", "ответ: адрес", dashed=True),
          E("cs2", "ch", "событие"), E("ch", "os2"), E("ch", "bs"), E("ch", "as")])

# ---------- Fig 1.3 + 1.4: producers, brokers, consumers, controllers ----------
D["ch01-cluster"] = dict(items=[
    T("Кластер Kafka: клиенты, broker и controller", 0, -60, 24, "#1971c2"),
    N("p1", "Producer:\nприложение A", 0, 40, "p", 260, 90),
    N("p2", "Producer:\nприложение B", 0, 220, "p", 260, 90),
    Z("Кластер Kafka", 420, -10, 560, 560),
    N("b1", "Broker 1\nхранит партиции", 520, 40, "pu", 360, 90),
    N("b2", "Broker 2\nхранит партиции", 520, 190, "pu", 360, 90),
    N("b3", "Broker 3\nхранит партиции", 520, 340, "pu", 360, 90),
    N("ctl", "KRaft controllers\nметаданные кластера,\nheartbeat от broker", 520, 640, "y", 360, 120),
    N("c1", "Consumer:\nприложение C", 1140, 40, "g", 260, 90),
    N("c2", "Consumer:\nприложение D", 1140, 220, "g", 260, 90),
], edges=[E("p1", "b1", "push"), E("p2", "b2", "push"),
          E("c1", "b1", "pull"), E("c2", "b2", "pull"),
          E("ctl", "b3", "следят за broker", dashed=True)])

# Fig 1.7 (Schema Registry) skipped: same idea as ch06-registry-flow.png
# ---------- Routing ----------
D["ch01-routing"] = dict(items=[
    T("Потоковое приложение разносит события по назначению", 0, -60, 24, "#1971c2"),
    N("cs", "CustomerService", 0, 180, "p", 260, 90),
    N("addr", "topic Addresses\nвсе изменения адреса", 380, 180, "pu", 280, 100),
    N("rs", "RoutingService\nчитает событие, смотрит\nна тип адреса", 780, 180, "y", 320, 110),
    N("ship", "topic ShippingAddresses", 1220, 40, "pu", 300, 90),
    N("bill", "topic BillingAddresses", 1220, 320, "pu", 300, 90),
    N("os", "OrderService", 1640, 40, "g", 240, 90),
    N("bs", "BillingService", 1640, 320, "g", 240, 90),
], edges=[E("cs", "addr"), E("addr", "rs"),
          E("rs", "ship", "shipping"), E("rs", "bill", "billing"),
          E("ship", "os"), E("bill", "bs")])

if __name__ == "__main__":
    run_all(D)
