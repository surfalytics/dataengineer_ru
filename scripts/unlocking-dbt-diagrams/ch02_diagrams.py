#!/usr/bin/env python3
"""Chapter 2 (data modeling) diagrams. Usage: ch02_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 2-1 (main diagram of the chapter): data models on the normalization scale
D["ch02-normalization-scale"] = dict(items=[
    T("Шкала нормализации: слева быстрая запись, справа быстрое чтение", 0, -60, 22, "#1971c2"),
    N("dv", "Data Vault\nhub, link, satellite\nсамая нормализованная", 0, 0, "pu", 300, 130),
    N("nf", "3NF\nреляционная модель\n(Inmon)", 420, 0, "y", 300, 130),
    N("dm", "Dimensional\nstar schema (Kimball)\nfact + dimension", 840, 0, "g", 300, 130),
    N("obt", "One Big Table\nвсё в одной таблице\nсамая денормализованная", 1260, 0, "p", 300, 130),
    N("w", "Запись быстрая,\nчтение медленное:\nисточники и аудит", 0, 240, "n", 300, 110),
    N("m", "Баланс: удобно читать,\nсерьёзное моделирование.\nВыбор автора для dbt", 630, 240, "g", 330, 110),
    N("r", "Чтение самое быстрое,\nно плохо растёт:\nдубли данных и кода", 1260, 240, "n", 300, 110),
], edges=[E("dv", "nf"), E("nf", "dm"), E("dm", "obt"), E("dv", "w"), E("dm", "m"), E("obt", "r")])

# Fig 2-2, 2-3: star schema with sales fact
D["ch02-star-schema"] = dict(items=[
    N("store", "dim_store\nмагазин, город,\nрегион", 520, -40, "y", 320, 120),
    N("prod", "dim_product\nназвание, категория,\nбренд, цвет", 0, 190, "y", 320, 120),
    N("fact", "fct_sales\nсумма, скидка, налог, ...\nключи: product, customer,\nstore, date", 520, 170, "g", 320, 160),
    N("cust", "dim_customer\nимя, пол,\nпочтовый индекс", 1040, 190, "y", 320, 120),
    N("date", "dim_date\nдень, месяц,\nквартал, год", 520, 420, "y", 320, 120),
], edges=[E("fact", "store"), E("fact", "prod"), E("fact", "cust"), E("fact", "date")])

# Fig 2-4 and the text: star vs snowflake
D["ch02-star-vs-snowflake"] = dict(items=[
    Z("Star schema: один join до товара", 0, -60, 700, 420),
    N("f1", "fct_sales", 40, 100, "g", 240, 110),
    N("p1", "dim_product\nназвание, категория,\nбренд", 400, 100, "y", 260, 110),
    Z("Snowflake: три join до того же", 820, -60, 1050, 420),
    N("f2", "fct_sales", 860, 100, "g", 240, 110),
    N("p2", "product\nid, название", 1220, 100, "y", 220, 110),
    N("c2", "category", 1580, 0, "y", 220, 90),
    N("b2", "brand", 1580, 200, "y", 220, 90),
    T("Сложность переехала к пользователю отчёта", 820, 340, 18, "#e03131"),
], edges=[E("f1", "p1"), E("f2", "p2"), E("p2", "c2"), E("p2", "b2")])

# Own: 9 steps of building a dimensional model (book section "Building a Dimensional Model")
D["ch02-build-steps"] = dict(items=[
    Z("Понять бизнес", 0, -60, 340, 520),
    N("s1", "1. Требования:\nинтервью\nсо стейкхолдерами", 30, 10, "y", 280, 100),
    N("s2", "2. Витрины (marts)\nи порядок работы", 30, 170, "y", 280, 100),
    N("s3", "3. Бизнес в технику:\nbus matrix, grain", 30, 330, "y", 280, 100),
    Z("Спроектировать", 480, -60, 340, 840),
    N("s4", "4. Измерения\nи факты: колонки", 510, 10, "g", 280, 100),
    N("s5", "5. Проверка дизайна\nс командой", 510, 170, "g", 280, 100),
    N("s6", "6. Source-to-Target\nMapping (STTM)", 510, 330, "g", 280, 100),
    N("s7", "7. ERD\n(по желанию)", 510, 490, "n", 280, 100),
    Z("Построить", 960, -60, 340, 520),
    N("s8", "8. Разработка:\nизмерения, факты,\nтесты, deploy", 990, 10, "pu", 280, 110),
    N("s9", "9. Развитие\nи следующая витрина", 990, 190, "pu", 280, 100),
], edges=[E("s1", "s2"), E("s2", "s3"), E("s4", "s5"), E("s5", "s6"), E("s6", "s7"), E("s8", "s9"),
          E("s1", "s4"), E("s4", "s8")])

if __name__ == "__main__":
    run_all(D)
