#!/usr/bin/env python3
"""Chapter 7 (approaches to design) diagrams. Usage: ch07_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 7-1: OLAP database architecture
D["ch07-oltp-olap"] = dict(items=[
    N("o1", "OLTP-база:\nмагазин", 0, 0, "n", 230, 90),
    N("o2", "OLTP-база:\nзаказы", 0, 150, "n", 230, 90),
    N("o3", "OLTP-база:\nплатежи", 0, 300, "n", 230, 90),
    N("dw", "Хранилище данных\n(data warehouse)", 330, 150, "db", 260, 90),
    N("cube", "OLAP cube или\ntabular cube:\nпредварительные\nагрегаты", 690, 130, "pu", 260, 130),
    N("bi", "Отчёты и\ndashboard:\nвремя, регион,\nпродукт", 1050, 130, "g", 240, 130),
], edges=[E("o1", "dw"), E("o2", "dw"), E("o3", "dw"),
          E("dw", "cube"), E("cube", "bi")])

# Fig 7-2: SMP and MPP
D["ch07-smp-mpp"] = dict(items=[
    T("SMP: один сервер, scale up", 0, -50, 22, "#1971c2"),
    N("cpu", "Несколько\nпроцессоров", 0, 0, "p", 240, 90),
    N("mem", "Общая память", 300, 0, "pu", 240, 90),
    N("disk", "Общий диск", 600, 0, "db", 240, 90),
    T("MPP: много серверов, scale out", 0, 250, 22, "#9c36b5"),
    N("ctl", "Control node:\nделит запрос\nна подзапросы", 400, 300, "y", 300, 100),
    N("c1", "Compute node 1\nсвои процессоры,\nпамять и диск", 0, 520, "p", 280, 110),
    N("c2", "Compute node 2\nсвои процессоры,\nпамять и диск", 410, 520, "p", 280, 110),
    N("c3", "Compute node 3\nсвои процессоры,\nпамять и диск", 820, 520, "p", 280, 110),
    T("Подзапросы идут вниз, частичные результаты возвращаются и склеиваются в control node", 0, 700, 18, "#495057"),
], edges=[E("cpu", "mem", head=False), E("mem", "disk", head=False),
          E("ctl", "c1"), E("ctl", "c2"), E("ctl", "c3")])

# Fig 7-3 and 7-4: lambda and kappa
D["ch07-lambda-kappa"] = dict(items=[
    T("Lambda: два пути, потом единый вид", 0, -50, 22, "#1971c2"),
    N("src", "Источники:\nпотоки и\nпакеты", 0, 60, "n", 230, 110),
    N("speed", "Speed layer\nбыстро, но грязно:\nтолько свежие данные", 340, 0, "p", 300, 100),
    N("batch", "Batch layer\nмедленно, но верно:\nвсе данные, ETL", 340, 160, "pu", 300, 100),
    N("serv", "Serving layer\nвыбирает batch\nили speed", 750, 60, "g", 270, 110),
    T("Kappa: только real-time", 0, 350, 22, "#9c36b5"),
    N("src2", "Источники:\nединый поток\nсобытий", 0, 410, "n", 230, 110),
    N("speed2", "Speed layer\nвсе события\nбез состояния", 340, 410, "p", 300, 110),
    N("serv2", "Serving layer", 750, 410, "g", 270, 110),
], edges=[E("src", "speed"), E("src", "batch"), E("speed", "serv"), E("batch", "serv"),
          E("src2", "speed2"), E("speed2", "serv2")])

# Fig 7-5: polyglot persistence
D["ch07-polyglot"] = dict(items=[
    N("app", "Платформа электронной торговли", 250, 0, "y", 600, 80),
    N("kv", "Key-value store\nкорзины и сессии:\nбыстрое чтение", 0, 200, "p", 250, 120),
    N("doc", "Document store\nготовые заказы:\nлегко писать и читать", 280, 200, "pu", 250, 120),
    N("rdb", "RDBMS\nсклад и цены:\nструктурированные данные", 560, 200, "db", 250, 120),
    N("gr", "Graph store\nсоциальный граф\nклиентов", 840, 200, "g", 250, 120),
], edges=[E("app", "kv"), E("app", "doc"), E("app", "rdb"), E("app", "gr")])

if __name__ == "__main__":
    run_all(D)
