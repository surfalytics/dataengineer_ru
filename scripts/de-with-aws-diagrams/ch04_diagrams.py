#!/usr/bin/env python3
"""Chapter 4 (Data Governance, Security, and Cataloging) diagrams. Usage: ch04_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- main: aspects of governance feed the catalog ----------
D["ch04-aspects"] = dict(items=[
    N("a1", "Безопасность\nи приватность:\nшифрование, PII, доступ", 0, 0, "r", 300, 110),
    N("a2", "Качество данных:\nправила проверки", 380, 0, "y", 300, 110),
    N("a3", "`data profiling`:\nформа данных по\nкаждому столбцу", 760, 0, "y", 300, 110),
    N("a4", "`lineage`:\nисточники и\nпреобразования", 1140, 0, "y", 300, 110),
    N("cat", "Каталог данных: поиск, описание, владелец, оценка качества", 380, 230, "p", 680, 100),
    N("use", "Потребитель находит набор,\nоценивает его и запрашивает доступ", 380, 450, "g", 680, 100),
], edges=[E("a1", "cat"), E("a2", "cat"), E("a3", "cat"), E("a4", "cat"), E("cat", "use")])

# ---------- tokenization: vault stays apart from the lake ----------
D["ch04-tokenization"] = dict(items=[
    N("raw", "Сырые данные\nс PII", 0, 0, "p", 260, 100),
    N("tok", "Система\n`tokenization`", 340, 0, "y", 260, 100),
    N("lake", "Озеро данных:\nтокены вместо PII", 760, 0, "g", 280, 100),
    N("an", "Аналитик видит\nтолько токены", 1120, 0, "g", 280, 100),
    N("vault", "`vault`: пары\nтокен - настоящее\nзначение", 340, 230, "r", 260, 120),
    N("auth", "Авторизованный\nпотребитель", 880, 240, "p", 280, 100),
], edges=[E("raw", "tok"), E("tok", "lake", "токены"), E("lake", "an"),
          E("tok", "vault", "пишет пары", dashed=True), E("auth", "vault", "вернуть значения")])

# ---------- catalogs: business vs technical ----------
D["ch04-catalogs"] = dict(items=[
    N("an", "Аналитик:\nищет и просит\nдоступ", 0, 0, "p", 260, 110),
    N("bc", "Бизнес-каталог:\nописание, теги, владелец,\nоценка качества, lineage", 340, 0, "g", 300, 110),
    N("tc", "Технический каталог\n(Glue Data Catalog):\nсхема, формат, партиции", 800, 0, "y", 300, 110),
    N("s3", "Файлы\nв S3", 1240, 0, "p", 240, 110),
    N("eng", "Athena, Glue ETL, EMR:\nзапрос по имени\nбазы и таблицы", 800, 240, "p", 300, 110),
    N("cr", "Glue `crawler`:\nзаполняет каталог", 1240, 240, "p", 260, 110),
], edges=[E("an", "bc"), E("bc", "tc", "связаны"), E("tc", "s3", "путь"),
          E("eng", "tc", "читает"), E("cr", "tc", "пишет")])

# ---------- Lake Formation: IAM-only vs IAM + Lake Formation ----------
D["ch04-lake-formation"] = dict(items=[
    Z("До Lake Formation: всё в IAM", -30, -70, 1420, 220),
    Z("С Lake Formation: два слоя прав", -30, 210, 1420, 250),
    N("u1", "Пользователь", 0, 0, "p", 240, 100),
    N("i1", "IAM-политика:\nGlue, S3 и Athena\nдля каждой таблицы", 340, 0, "y", 300, 100),
    N("d1", "Каталог Glue\nи файлы S3", 740, 0, "g", 280, 100),
    N("u2", "Пользователь", 0, 280, "p", 240, 100),
    N("i2", "IAM: широкий доступ\nк Glue, Lake Formation\nи Athena", 340, 280, "y", 300, 100),
    N("lf", "Lake Formation:\n`grant` и `revoke` по\nтаблицам и столбцам", 740, 280, "r", 300, 100),
    N("s3", "S3: чтение по\nвременным\nключам", 1140, 280, "g", 240, 100),
], edges=[E("u1", "i1"), E("i1", "d1"), E("u2", "i2"), E("i2", "lf"), E("lf", "s3")])

if __name__ == "__main__":
    run_all(D)
