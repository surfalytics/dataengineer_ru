#!/usr/bin/env python3
"""Chapter 15 (data mesh) diagrams. Usage: ch15_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- main: central data lake vs data mesh ----------
D["ch15-central-vs-mesh"] = dict(items=[
    T("Централизованный data lake: одна команда на всех", 0, 0, 20, "#e03131"),
    N("a1", "Домены:\nтранзакционные системы", 0, 50, "p", 300, 100),
    N("a2", "Центральная команда data engineering:\ningestion, ETL, очередь заявок", 380, 50, "r", 340, 100),
    N("a3", "Один центральный\ndata lake", 800, 50, "y", 280, 100),
    N("a4", "Бизнес-пользователи\nждут своей очереди", 1160, 50, "q", 300, 100),
    T("Data mesh: каждый домен отвечает за свои аналитические данные", 0, 250, 20, "#2f9e44"),
    N("m1", "Домены: транзакционные данные\nи свои data products", 0, 300, "g", 300, 100),
    N("m2", "Центральный каталог:\nпоиск, запрос доступа,\nавтоматический data sharing", 380, 300, "y", 340, 110),
    N("m3", "Другие домены:\ndata consumers (и сами\nмогут быть producers)", 800, 300, "p", 320, 110),
    N("m4", "Команда платформы:\nинфраструктура без бизнес-логики", 0, 480, "pu", 300, 100),
    N("m5", "Группа governance:\nобщие стандарты и автопроверки", 380, 480, "pu", 340, 100),
], edges=[E("a1", "a2"), E("a2", "a3"), E("a3", "a4"),
          E("m1", "m2"), E("m2", "m3"),
          E("m4", "m1", dashed=True), E("m5", "m2", dashed=True)])

# ---------- four principles -> what they mean -> who does it ----------
D["ch15-four-principles"] = dict(items=[
    N("p1", "1. Домены владеют\nаналитическими данными", 0, 0, "pu", 320, 90),
    N("p2", "2. Data as a product", 380, 0, "pu", 320, 90),
    N("p3", "3. Self-service платформа\nданных", 760, 0, "pu", 320, 90),
    N("p4", "4. Federated computational\ngovernance", 1140, 0, "pu", 320, 90),
    N("w1", "Домен сам делает и транзакционные,\nи аналитические данные", 0, 170, "g", 320, 100),
    N("w2", "Владелец, SLA, документация,\nпоиск и защита данных", 380, 170, "g", 320, 100),
    N("w3", "Центр даёт инфраструктуру,\nа бизнес-логику пишут домены", 760, 170, "g", 320, 100),
    N("w4", "Стандарты задают все вместе,\nавтоматика проверяет", 1140, 170, "g", 320, 100),
    N("r1", "Руководитель домена,\nинженеры домена", 0, 350, "y", 320, 90),
    N("r2", "Data product owner", 380, 350, "y", 320, 90),
    N("r3", "Data platform owner\nи команда платформы", 760, 350, "y", 320, 90),
    N("r4", "Data stewards\nи владельцы платформы", 1140, 350, "y", 320, 90),
], edges=[E("p1", "w1"), E("p2", "w2"), E("p3", "w3"), E("p4", "w4"),
          E("w1", "r1"), E("w2", "r2"), E("w3", "r3"), E("w4", "r4")])

# ---------- Figure 15.2: data mesh with AWS-native services ----------
D["ch15-datazone-flow"] = dict(items=[
    N("s1", "1. Data product в S3;\ncrawler пишет схему в\nGlue Data Catalog (sales)", 0, 0, "g", 340, 110),
    N("s2", "2. Sales добавляет data source\nв DataZone, метаданные —\nчерез form и glossary", 440, 0, "g", 340, 110),
    N("cat", "Аккаунт data mesh:\nDataZone domain\nи data portal (каталог)", 880, 0, "y", 340, 110),
    N("m3", "3. Marketing ищет в каталоге\nи подписывается", 880, 200, "p", 340, 100),
    N("ap", "3. Sales одобряет\nподписку", 440, 200, "g", 340, 100),
    N("lf", "4. DataZone через Lake Formation\nшарит таблицу из Glue sales\nв Glue marketing", 0, 200, "pu", 340, 110),
    N("at", "5. Marketing запрашивает через Athena:\nданные остаются в S3 sales", 0, 400, "p", 340, 100),
], edges=[E("s1", "s2"), E("s2", "cat"), E("cat", "m3"),
          E("m3", "ap"), E("ap", "lf"), E("lf", "at")])

# ---------- Figure 15.3: data mesh with non-AWS services ----------
D["ch15-snowflake-flow"] = dict(items=[
    N("n1", "1. Data product лежит\nв Snowflake (sales)", 0, 0, "g", 340, 100),
    N("n2", "2. Sales регистрирует его в Collibra\n(JDBC) и добавляет\nбизнес-метаданные", 440, 0, "g", 340, 110),
    N("n3", "3. Marketing находит data product,\nподписывается; sales одобряет", 880, 0, "p", 340, 110),
    N("n4", "4. Collibra создаёт тикет в ServiceNow;\nадминистратор делает share\nмежду кластерами Snowflake", 880, 200, "y", 380, 110),
    N("n5", "5. Marketing запрашивает данные\nв своём Snowflake", 440, 200, "p", 340, 100),
    N("o1", "Вариант: автоматический share\nчерез интеграцию Collibra", 880, 400, "q", 340, 90),
    N("o2", "Вариант: query federation (Starburst):\nбез копирования, но +сервер и задержка", 440, 400, "q", 380, 100),
], edges=[E("n1", "n2"), E("n2", "n3"), E("n3", "n4"), E("n4", "n5"),
          E("n4", "o1", dashed=True), E("n5", "o2", dashed=True)])

if __name__ == "__main__":
    run_all(D)
