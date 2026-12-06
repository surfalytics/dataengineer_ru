#!/usr/bin/env python3
"""Chapter 6 (events and notifications) diagrams. Usage: ch06_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 6-3: reference architecture (main diagram of the chapter)
D["ch06-eda-reference"] = dict(items=[
    N("p1", "Producer:\nприложение домена A", 0, 0, "n", 230, 90),
    N("p2", "Producer:\nприложение домена B", 0, 140, "n", 230, 90),
    N("b1", "Event broker\nна стороне provider", 330, 70, "p", 230, 100),
    N("f1", "Функции:\nпроверка, дубли,\nмаршрутизация", 660, 70, "y", 230, 100),
    N("b2", "Event broker\nна стороне consumer", 990, 70, "p", 230, 100),
    N("c1", "Consumer:\nдомен C", 1320, 0, "g", 230, 90),
    N("c2", "Consumer:\nдомен D", 1320, 140, "g", 230, 90),
    N("m1", "Config store: какие потоки\nсвязаны между собой", 560, 330, "pu", 270, 90),
    N("m2", "Schema registry:\nсхемы, версии, владельцы", 880, 330, "pu", 270, 90),
], edges=[E("p1", "b1"), E("p2", "b1"), E("b1", "f1"), E("f1", "b2"),
          E("b2", "c1"), E("b2", "c2"), E("m1", "f1"), E("m2", "f1")])

# Fig 6-4 + 6-5 + 6-6 in one: what can be added behind the brokers
D["ch06-eda-extended"] = dict(items=[
    N("src", "Producer", 0, 190, "n", 200, 90),
    N("br", "Event broker +\nфункции", 300, 190, "p", 230, 100),
    N("dp", "Data product\n(долгое хранение,\nbatch + stream)", 700, 0, "g", 260, 100),
    N("es", "Event store\n(события не удаляются,\nможно перечитать)", 700, 190, "y", 260, 100),
    N("an", "Streaming analytics\n(окна, скоринг,\nreal-time отчёты)", 700, 380, "pu", 260, 100),
    N("cs", "Consumer", 1100, 190, "g", 200, 90),
], edges=[E("src", "br"), E("br", "dp"), E("br", "es"), E("br", "an"),
          E("dp", "cs"), E("es", "cs"), E("an", "cs")])

# own: notification vs event-carried state transfer
D["ch06-notification-vs-state"] = dict(items=[
    Z("Уведомление: только ссылка на изменение", -20, -60, 1060, 290),
    N("n1", "Producer", 0, 0, "n", 200, 90),
    N("n2", "Событие:\n{id}", 340, 0, "y", 200, 90),
    N("n3", "Consumer", 840, 0, "g", 200, 90),
    N("n4", "API producer:\nтекущее состояние", 340, 120, "n", 200, 80),
    Z("Событие с полным состоянием", -20, 290, 1060, 190),
    N("s1", "Producer", 0, 350, "n", 200, 90),
    N("s2", "Событие:\nid + имя, адрес,\nтелефоны", 340, 350, "y", 200, 90),
    N("s3", "Consumer\nстроит свою копию", 840, 350, "g", 200, 90),
], edges=[E("n1", "n2"), E("n2", "n3"), E("n3", "n4", "запрос состояния"),
          E("s1", "s2"), E("s2", "s3")])

# own: segregation of internal and business streams
D["ch06-stream-segregation"] = dict(items=[
    Z("Внутри домена: internal streams", -20, -60, 1060, 190),
    N("a1", "Компонент\nприложения 1", 0, 0, "n", 220, 90),
    N("a2", "Internal stream:\nтехнический формат", 400, 0, "y", 240, 90),
    N("a3", "Компонент\nприложения 2", 820, 0, "n", 220, 90),
    Z("Между доменами: business streams", -20, 230, 1060, 190),
    N("b1", "Business stream:\nread-optimized, версии,\nописан в реестре", 400, 290, "g", 240, 100),
    N("b2", "Consumer\nдругого домена", 820, 290, "g", 220, 90),
], edges=[E("a1", "a2"), E("a2", "a3"), E("a2", "b1", "очистка и\nпреобразование"), E("b1", "b2")])

if __name__ == "__main__":
    run_all(D)
