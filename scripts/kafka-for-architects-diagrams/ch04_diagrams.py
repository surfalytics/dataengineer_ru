#!/usr/bin/env python3
"""Chapter 4 (Creating consumer applications) diagrams. Usage: ch04_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- Fig 4.2, 4.4-4.6: две группы читают один topic ----------
D["ch04-consumer-groups"] = dict(items=[
    T("Стрелки показывают поток данных. Каждый consumer сам запрашивает данные (pull).", 0, -100, 20, "#1971c2"),
    Z("group.id = cust360 (Customer360Service)", -60, -50, 380, 520),
    Z("group.id = report (ReportingService)", 1080, -50, 380, 700),
    N("p0", "Profiles\nпартиция 0", 560, 0, "pu", 240, 80),
    N("p1", "Profiles\nпартиция 1", 560, 130, "pu", 240, 80),
    N("p2", "Profiles\nпартиция 2", 560, 260, "pu", 240, 80),
    N("p3", "Profiles\nпартиция 3", 560, 390, "pu", 240, 80),
    N("c1", "consumer 1\nпартиции 0 и 1", 0, 50, "g", 260, 90),
    N("c2", "consumer 2\nпартиции 2 и 3", 0, 330, "g", 260, 90),
    N("r1", "consumer 1\nпартиция 0", 1140, 0, "y", 260, 80),
    N("r2", "consumer 2\nпартиция 1", 1140, 130, "y", 260, 80),
    N("r3", "consumer 3\nпартиция 2", 1140, 260, "y", 260, 80),
    N("r4", "consumer 4\nпартиция 3", 1140, 390, "y", 260, 80),
    N("r5", "consumer 5\nпростаивает:\nпартиций не хватило", 1140, 520, "n", 260, 100),
], edges=[E("p0", "c1"), E("p1", "c1"), E("p2", "c2"), E("p3", "c2"),
          E("p0", "r1"), E("p1", "r2"), E("p2", "r3"), E("p3", "r4")])

# ---------- Fig 4.7-4.9: как группа находит coordinator и делит партиции ----------
D["ch04-join-protocol"] = dict(items=[
    T("Запуск группы: четыре шага. Данные consumer потом читают у leader партиций напрямую.", 0, -60, 20, "#1971c2"),
    N("s1", "1. FindCoordinator\nconsumer спрашивает любой\nbroker: кто coordinator группы?", 0, 0, "p", 340, 110),
    N("s2", "2. JoinGroup\nвсе consumer просят\nвступить в группу", 440, 0, "p", 340, 110),
    N("s3", "3. Расчёт назначения\ngroup leader применяет\npartition.assignment.strategy", 880, 0, "pu", 340, 110),
    N("s4", "4. SyncGroup\ncoordinator раздаёт\nназначения всем consumer", 1320, 0, "g", 340, 110),
    N("d1", "Broker называет coordinator:\nнапример, broker 2.\nУ каждой группы он свой.", 0, 230, "n", 340, 110),
    N("d2", "Каждый consumer получает\nmember ID. Один из них станет\ngroup leader и получит список\nчленов и их подписки.", 440, 230, "n", 340, 130),
    N("d3", "Leader считает, кому какие\nпартиции, и отправляет\nрезультат coordinator.", 880, 230, "n", 340, 110),
    N("d4", "Consumer не общаются друг\nс другом: только с coordinator.", 1320, 230, "n", 340, 110),
], edges=[E("s1", "s2"), E("s2", "s3"), E("s3", "s4"),
          E("s1", "d1", dashed=True), E("s2", "d2", dashed=True),
          E("s3", "d3", dashed=True), E("s4", "d4", dashed=True)])

# ---------- Fig 4.12-4.14: что происходит с партициями при сбое ----------
D["ch04-assignors-failure"] = dict(items=[
    T("Два topic по две партиции (Profiles и Invoices), три consumer. Consumer 2 падает.", 0, -60, 20, "#1971c2"),
    N("before", "До сбоя (RoundRobin и Sticky одинаково)\nconsumer 1: Profiles-0, Invoices-1\nconsumer 2: Profiles-1\nconsumer 3: Invoices-0", 330, 0, "p", 600, 150),
    N("rr", "RoundRobinAssignor раздаёт заново с нуля\nconsumer 1: Profiles-0, Invoices-0\nconsumer 3: Profiles-1, Invoices-1\nПереехали три партиции", 0, 330, "r", 600, 150),
    N("st", "StickyAssignor сохраняет что можно\nconsumer 1: Profiles-0, Invoices-1\nconsumer 3: Invoices-0, Profiles-1\nПереехала одна партиция: Profiles-1", 660, 330, "g", 600, 150),
    T("Range: партиции с одинаковым индексом двух topic попадают к одному consumer", 0, 560, 20, "#2f9e44"),
], edges=[E("before", "rr", "сбой"), E("before", "st", "сбой")])

# ---------- Fig 4.20, 4.21: offset, lag и auto.offset.reset ----------
D["ch04-offsets-lag"] = dict(items=[
    T("Одна партиция: сообщения с offset 21-26, следующая запись получит offset 27", 0, -60, 20, "#1971c2"),
    N("o21", "21", 0, 0, "n", 150, 80),
    N("o22", "22", 170, 0, "n", 150, 80),
    N("o23", "23", 340, 0, "y", 150, 80),
    N("o24", "24", 510, 0, "y", 150, 80),
    N("o25", "25", 680, 0, "y", 150, 80),
    N("o26", "26", 850, 0, "y", 150, 80),
    N("o27", "27\nпока пусто", 1020, 0, "p", 150, 80),
    N("earliest", "auto.offset.reset=earliest\nновая группа начнёт с 21", 0, 220, "g", 300, 90),
    N("commit", "committed offset группы = 23\nпосле перезапуска читаем с 23", 400, 220, "pu", 340, 90),
    N("latest", "auto.offset.reset=latest\nновая группа начнёт с 27", 900, 220, "g", 300, 90),
    N("lag", "lag = 27 - 23 = 4 сообщения: 23, 24, 25 и 26 ещё не обработаны", 330, 420, "r", 640, 80),
    T("серые: обработаны, жёлтые: ещё нет", 0, 110, 16),
], edges=[E("earliest", "o21"), E("commit", "o23"), E("latest", "o27")])

if __name__ == "__main__":
    run_all(D)
