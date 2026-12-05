#!/usr/bin/env python3
"""Chapter 4 (introduction to data contracts) diagrams. Usage: ch04_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 4-4: the data contract workflow (main diagram of the chapter)
D["ch04-workflow"] = dict(items=[
    Z("Consumer: требование", -20, -70, 600, 200),
    N("w1", "1. Consumer находит\nограничение данных", 0, 0, "y", 260, 100),
    N("w2", "2. Consumer просит\ndata contract\nдля data asset", 320, 0, "y", 240, 100),
    Z("Producer: проверка и код", 600, -70, 600, 200),
    N("w3", "3. Producer решает,\nвыполним ли контракт", 620, 0, "pu", 260, 100),
    N("w4", "4. Контракт записан\nкак код (YAML)\nв git", 940, 0, "pu", 240, 100),
    Z("CI/CD: каждый pull request", 600, 190, 600, 400),
    N("w5", "5. Producer открывает\npull request\nна изменение data asset", 940, 260, "db", 240, 100),
    N("w6", "6. CI/CD сам проверяет:\nнарушает ли изменение\nконтракт", 620, 260, "db", 260, 100),
    N("w7", "7a. Нарушение:\nвладельцев уведомляют,\nдействует failure protocol", 620, 430, "r", 260, 100),
    N("w8", "7b. Проверка пройдена:\ndata asset обновлён\nдля downstream", 940, 430, "g", 240, 100),
], edges=[E("w1", "w2"), E("w2", "w3"), E("w3", "w4"), E("w4", "w5"),
          E("w5", "w6"), E("w6", "w7"), E("w6", "w8")])

# Fig 4-6: where to implement data contracts (stages A-G)
D["ch04-lifecycle"] = dict(items=[
    N("s1", "Сторонние данные", 0, 0, "n", 200, 80),
    N("s2", "Product interface", 0, 160, "n", 200, 80),
    N("db1", "OLTP:\nтранзакционная БД", 330, 80, "db", 220, 100),
    N("db2", "OLAP:\nаналитическая БД", 680, 80, "db", 220, 100),
    N("dp", "Data products:\nдашборды, модели", 1030, 80, "pu", 220, 100),
    N("bu", "Бизнес-\nпользователи", 1030, 280, "n", 220, 90),
    N("s3", "Сторонние данные\n(CRM, SaaS)", 680, 280, "n", 220, 90),
    T("A: контракт трудно навязать третьей стороне", 0, -50, 18, "#868e96"),
    T("C: лучшее место для старта", 330, 200, 22, "#2f9e44"),
    T("E: потом, после C", 1030, -50, 18, "#868e96"),
    T("F: обратный поток (reverse ETL) из OLAP в OLTP встречается редко", 0, 410, 18, "#868e96"),
], edges=[E("s1", "db1", "A"), E("s2", "db1", "B"), E("db1", "db2", "C"),
          E("s3", "db2", "D"), E("db2", "dp", "E"), E("dp", "bu", "G")])

# own (book text): maturity curve of data contracts
D["ch04-maturity"] = dict(items=[
    N("m1", "1. Awareness\nПонять, кто и как\nиспользует данные", 0, 0, "y", 300, 110),
    N("m2", "2. Collaboration\nПредупреждать до\nbreaking change", 380, 0, "pu", 300, 110),
    N("m3", "3. Ownership\nProducer сам задаёт\nконтракты", 760, 0, "g", 300, 110),
    N("g1", "Видимость:\nкто зависит\nот моих данных", 0, 180, "n", 300, 100),
    N("g2", "Защита данных\nна источнике\nчерез контракт", 380, 180, "n", 300, 100),
    N("g3", "Ответственность\nи версии контрактов", 760, 180, "n", 300, 100),
    T("Контракты начинает consumer", 0, -50, 20, "#e8590c"),
    T("Контракты начинает producer", 760, -50, 20, "#2f9e44"),
], edges=[E("m1", "m2"), E("m2", "m3"), E("m1", "g1"), E("m2", "g2"), E("m3", "g3")])

# Fig 4-8: contracts (laser pointer) and observability (flashlight)
D["ch04-contracts-vs-observability"] = dict(items=[
    Z("Data observability: фонарик", -20, -70, 560, 380),
    N("o1", "Видит всю систему:\nингест, обработка, выдача", 20, 0, "db", 480, 90),
    N("o2", "Ловит неизвестные\nпроблемы после события", 20, 130, "r", 480, 90),
    N("o3", "Результат: идеи для\nновых проверок", 20, 250, "n", 480, 70),
    Z("Data contract: лазерная указка", 620, -70, 560, 380),
    N("c1", "Смотрит на важные\ndata asset (доход, руководство)", 660, 0, "pu", 480, 90),
    N("c2", "Предотвращает известные\nпроблемы до слияния PR", 660, 130, "g", 480, 90),
    N("c3", "Результат: явные\nограничения в CI/CD", 660, 250, "n", 480, 70),
], edges=[E("o3", "c3", "правила", dashed=True)])

if __name__ == "__main__":
    run_all(D)
