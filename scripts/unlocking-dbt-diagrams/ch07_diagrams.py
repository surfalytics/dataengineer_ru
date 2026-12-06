#!/usr/bin/env python3
"""Chapter 7 (Jinja, macros, packages) diagrams. Usage: ch07_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Main diagram (idea of the whole chapter): Jinja is rendered before SQL reaches the warehouse
D["ch07-jinja-compile"] = dict(items=[
    N("src", "Файл model:\nSQL + Jinja\n{{ ref() }}, for, macro", 0, 0, "y", 280, 120),
    N("jinja", "dbt compile:\nJinja подставляет\nтекст в шаблон", 420, 0, "pu", 280, 120),
    N("sql", "Чистый SQL\nв target/compiled", 840, 0, "g", 280, 120),
    N("wh", "Хранилище\nвыполняет SQL", 1260, 0, "db", 260, 120),
    N("inp", "Что подставляется:\nvar, env_var, target,\nmacros, пакеты", 420, 250, "p", 280, 120),
], edges=[E("src", "jinja"), E("jinja", "sql"), E("sql", "wh"), E("inp", "jinja")])

# Fig own (listings 7-6, 7-7, 7-8): list in a macro, loop writes the repeated columns
D["ch07-loop-expansion"] = dict(items=[
    N("mac", "Макрос\nget_order_statuses():\nplaced, shipped, returned", 0, 0, "pu", 300, 120),
    N("loop", "Цикл for в model:\nодин шаблон\ncount(case when ...)", 440, 0, "y", 300, 120),
    N("out", "Скомпилированный SQL:\nтри колонки count(...)\nс запятыми между ними", 880, 0, "g", 320, 120),
    N("last", "loop.last: запятая\nпосле каждой колонки,\nкроме последней", 440, 250, "n", 300, 110),
    N("edit", "Новый статус:\nправим список\nв одном месте", 0, 250, "p", 300, 110),
], edges=[E("mac", "loop"), E("loop", "out"), E("last", "loop"), E("edit", "mac")])

# Fig 7-1 (idea) + listing 7-9: generate_schema_name
D["ch07-schema-name"] = dict(items=[
    N("m", "Model в папке с\n+schema: marts", 0, 150, "db", 260, 110),
    N("q", "Наш макрос:\ntarget.name == 'prod'\nи custom schema задана?", 400, 150, "y", 300, 120),
    N("prod", "prod: схема marts\n(имя target не добавляем)", 860, 0, "g", 320, 110),
    N("dev", "Другая среда: схема target,\nнапример dev_anna\n(custom schema игнорируем)", 860, 300, "pu", 340, 120),
    N("def", "Макрос dbt по умолчанию:\ntarget schema + _ + custom schema:\ndev_anna_marts", 400, 420, "n", 340, 110),
], edges=[E("m", "q"), E("q", "prod"), E("q", "dev")])

# Listings with var, run_query, this: backfill of an incremental model
D["ch07-backfill"] = dict(items=[
    N("run", "dbt run для\nincremental-модели", 0, 150, "db", 260, 110),
    N("q", "Передан ли\n--vars backfill_date?", 400, 150, "y", 280, 110),
    N("yes", "Да: where updated_at >=\nbackfill_date\n(пересчёт прошлого)", 820, 0, "g", 320, 120),
    N("no", "Нет: where updated_at >=\nmax(updated_at) из this\n(обычный запуск)", 820, 300, "pu", 320, 120),
    N("exe", "run_query работает\nтолько при execute:\nпри разборе проекта\nзапрос не идёт", 400, 330, "n", 280, 130),
], edges=[E("run", "q"), E("q", "yes"), E("q", "no"), E("exe", "no")])

if __name__ == "__main__":
    run_all(D)
