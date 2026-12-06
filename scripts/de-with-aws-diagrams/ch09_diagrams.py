#!/usr/bin/env python3
"""Глава 9. Data marts и Amazon Redshift. Usage: ch09_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Холодные, тёплые и горячие данные: где лежат и для чего нужны
D["ch09-data-temperature"] = dict(items=[
    Z("Cold: хранить, но почти не читать", 0, 0, 380, 520),
    Z("Warm: читать по запросу", 440, 0, 380, 520),
    Z("Hot: читать всё время и быстро", 880, 0, 380, 520),
    N("c1", "Cold data", 40, 70, "n", 300, 70),
    N("c2", "S3 Glacier:\nInstant, Flexible,\nDeep Archive", 40, 180, "n", 300, 110),
    N("c3", "Логи для аудита,\nисторические данные\nдля будущего ML", 40, 340, "n", 300, 110),
    N("w1", "Warm data", 480, 70, "y", 300, 70),
    N("w2", "S3 Standard,\nStandard-IA,\nIntelligent-Tiering", 480, 180, "y", 300, 110),
    N("w3", "Зоны озера, ETL jobs,\nad hoc-запросы", 480, 340, "y", 300, 110),
    N("h1", "Hot data", 920, 70, "r", 300, 70),
    N("h2", "Redshift\nQuickSight SPICE", 920, 180, "r", 300, 110),
    N("h3", "BI-дашборды,\nKPI для руководства", 920, 340, "r", 300, 110),
    T("Дешевле хранить, дольше ждать ответа  <-->  дороже хранить, ответ за миллисекунды", 60, 550, 20),
], edges=[])

# Leader node, compute nodes и slices (рис. 9.1 и 9.2)
D["ch09-redshift-architecture"] = dict(items=[
    N("cl", "Клиент:\nBI-инструмент, SQL", 0, 0, "n", 240, 100),
    N("ln", "Leader node\nплан запроса, Zone Maps,\nитоговая сборка", 360, 0, "p", 320, 100),
    Z("Compute node 1", 0, 220, 460, 300),
    Z("Compute node 2", 520, 220, 460, 300),
    N("s1", "Slice 1\nсвои CPU, память,\nдиск", 20, 280, "g", 200, 110),
    N("s2", "Slice 2\nсвои CPU, память,\nдиск", 240, 280, "g", 200, 110),
    N("s3", "Slice 3\nсвои CPU, память,\nдиск", 540, 280, "g", 200, 110),
    N("s4", "Slice 4\nсвои CPU, память,\nдиск", 760, 280, "g", 200, 110),
    T("Столбцы лежат на диске блоками по 1 MB", 20, 440, 18),
    T("Запрос идёт со скоростью самого медленного slice", 540, 440, 18),
], edges=[E("cl", "ln"), E("ln", "s1"), E("ln", "s2"), E("ln", "s3"), E("ln", "s4")])

# Стили распределения ALL, EVEN, KEY
D["ch09-distribution-styles"] = dict(items=[
    Z("ALL: маленький dimension на каждом slice", 0, 0, 1100, 200),
    N("a1", "Slice 1\ndimension целиком\nчасть fact", 20, 60, "g", 300, 110),
    N("a2", "Slice 2\ndimension целиком\nчасть fact", 380, 60, "g", 300, 110),
    N("ar", "JOIN локально,\nно места больше,\nзагрузка медленнее", 740, 60, "y", 340, 110),
    Z("EVEN: строки по кругу", 0, 240, 1100, 200),
    N("e1", "Slice 1\nстроки 1, 3, 5...", 20, 300, "p", 300, 110),
    N("e2", "Slice 2\nстроки 2, 4, 6...", 380, 300, "p", 300, 110),
    N("er", "Нагрузка ровная,\nно JOIN двигает\nданные между slices", 740, 300, "y", 340, 110),
    Z("KEY: хеш столбца, например product_id", 0, 480, 1100, 200),
    N("k1", "Slice 1\nproduct_id A, C...\nв обеих таблицах", 20, 540, "q", 300, 110),
    N("k2", "Slice 2\nproduct_id B, D...\nв обеих таблицах", 380, 540, "q", 300, 110),
    N("kr", "JOIN локально;\nнужен ключ с большим\nчислом значений", 740, 540, "g", 340, 110),
], edges=[E("a2", "ar"), E("e2", "er"), E("k2", "kr")])

# Озеро и хранилище: COPY, UNLOAD, Spectrum
D["ch09-lake-warehouse"] = dict(items=[
    N("a", "S3: curated zone\n(свежие данные)", 0, 0, "n", 300, 100),
    N("c", "S3: выгрузка из Redshift\n(Parquet, partitions)", 0, 160, "n", 300, 100),
    N("b", "S3: всё озеро,\nвключая историю", 0, 340, "n", 300, 100),
    N("r", "Redshift:\nlocal tables (RMS)", 760, 0, "r", 320, 100),
    N("sp", "Redshift Spectrum:\nexternal tables", 760, 340, "p", 320, 100),
    N("cat", "Glue Data Catalog\n(схемы таблиц)", 760, 560, "g", 320, 100),
    T("JOIN локальной и внешней таблицы в одном запросе", 380, 220, 18),
], edges=[E("a", "r", "COPY"), E("r", "c", "UNLOAD"), E("b", "sp", "читает файлы напрямую"),
          E("sp", "cat"), E("r", "sp")])

if __name__ == "__main__":
    run_all(D)
