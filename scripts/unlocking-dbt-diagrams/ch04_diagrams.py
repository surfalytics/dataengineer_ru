#!/usr/bin/env python3
"""Chapter 4 (sources and seeds) diagrams. Usage: ch04_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 4-1, 4-2 (idea): one declaration of a source, used by models (main diagram of the chapter)
D["ch04-sources-flow"] = dict(items=[
    N("raw", "Хранилище:\nproduct.items\nproduct.purchases", 0, 0, "db", 260, 110),
    N("yml", "sources.yml:\nимя, база, схема,\nтаблицы: один раз", 380, 0, "y", 280, 110),
    N("model", "Модель:\nsource('product',\n'items')", 780, 0, "pu", 260, 110),
    N("sql", "Скомпилированный SQL:\nпоказывает реальный\nадрес таблицы", 1160, 0, "g", 280, 110),
    N("env", "env_var: схема и база\nзависят от среды\n(dev, QA, prod)", 380, 230, "p", 280, 100),
], edges=[E("raw", "yml"), E("yml", "model"), E("model", "sql"), E("env", "yml")])

# Fig 4-3, 4-4 (idea): thresholds of source freshness
D["ch04-freshness-scale"] = dict(items=[
    T("Возраст самой новой строки в loaded_at_field (пороги из примера книги)", 0, -50, 20, "#1971c2"),
    N("ok", "до 24 часов:\nвсё в порядке (pass)", 0, 0, "g", 280, 100),
    N("warn", "24-48 часов:\nwarn_after, сообщение\nв логе, сборка идёт", 400, 0, "y", 300, 100),
    N("err", "больше 48 часов:\nerror_after, проверка\nпадает", 820, 0, "r", 300, 100),
    N("tight", "Таблица может\nпереопределить пороги:\nближайшая настройка важнее", 400, 220, "p", 300, 110),
    N("skip", "freshness: null\nтаблицу не проверяют", 820, 220, "n", 300, 110),
], edges=[E("ok", "warn"), E("warn", "err"), E("tight", "warn"), E("skip", "err")])

# Fig 4-6 and the text: seed or source
D["ch04-seed-or-source"] = dict(items=[
    N("q", "Нужны данные\nв проекте dbt.\nSeed или source?", 0, 150, "y", 260, 120),
    N("a", "Маленькие (до 5 000 строк,\nдо 1 МБ), почти не меняются,\nне секретные", 420, 0, "g", 340, 110),
    N("b", "Большие, часто меняются,\nсырой экспорт, секретные", 420, 300, "pu", 340, 110),
    N("seed", "Seed: CSV в папке seeds/,\nв git, на ревью.\ndbt seed, ref()", 900, 0, "g", 340, 110),
    N("src", "Source: данные грузит\nвнешний процесс.\nsource()", 900, 300, "pu", 340, 110),
], edges=[E("q", "a"), E("q", "b"), E("a", "seed"), E("b", "src")])

# own (book text, section "Selecting from Source Freshness"): event-based build
D["ch04-fresher-flow"] = dict(items=[
    N("a", "dbt source freshness:\nсохраняет\ntarget/sources.json", 0, 0, "db", 260, 110),
    N("b", "Новая проверка\nсравнивается с прошлым\nснимком (--state)", 400, 0, "y", 260, 110),
    N("c", "source_status:fresher+:\nsource с новыми данными\nи всё, что ниже", 800, 0, "pu", 280, 110),
    N("d", "dbt build:\nтолько нужные модели", 1220, 0, "g", 260, 110),
    N("n", "Данные не менялись:\nничего не выбрано,\nсборка пропущена", 800, 230, "n", 280, 110),
], edges=[E("a", "b"), E("b", "c"), E("c", "d"), E("c", "n")])

if __name__ == "__main__":
    run_all(D)
