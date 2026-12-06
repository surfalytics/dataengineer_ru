#!/usr/bin/env python3
"""Chapter 5 (models) diagrams. Usage: ch05_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Main idea of the chapter: one SELECT, five ways to save it (materializations)
D["ch05-materializations"] = dict(items=[
    N("model", "Модель:\nSELECT в файле .sql\n+ config(materialized=...)", 640, 0, "y", 300, 110),
    N("view", "view\nзапрос выполняется\nпри каждом чтении", 0, 260, "g", 260, 120),
    N("table", "table\nданные хранятся,\nтаблица пересоздаётся\nцеликом", 320, 260, "pu", 260, 120),
    N("inc", "incremental\nдобавляет только\nновые и изменённые\nстроки", 640, 260, "p", 260, 120),
    N("eph", "ephemeral\nвстраивается как CTE,\nобъекта в базе нет", 960, 260, "n", 260, 120),
    N("mv", "materialized_view\nданные хранит и\nобновляет платформа", 1280, 260, "db", 260, 120),
    T("Порядок усложнения для SQL-моделей: view, table, incremental", 0, 440, 18),
], edges=[E("model", "view"), E("model", "table"), E("model", "inc"), E("model", "eph"), E("model", "mv")])

# Section "View (Plus, Model Basics)": what dbt does when it runs a model
D["ch05-compile-run"] = dict(items=[
    N("src", "Файл модели:\nconfig + SELECT\nс ref()", 0, 0, "y", 260, 110),
    N("comp", "Compile:\nconfig убран,\nref заменён на имя\nтаблицы", 380, 0, "g", 260, 110),
    N("run", "Run SQL:\nSELECT обёрнут\nв create view /\ncreate table", 760, 0, "pu", 260, 110),
    N("db", "Объект в\nхранилище", 1140, 0, "db", 240, 110),
    N("c", "target/compiled/", 380, 200, "n", 260, 70),
    N("r", "target/run/", 760, 200, "n", 260, 70),
], edges=[E("src", "comp"), E("comp", "run"), E("run", "db"), E("comp", "c", dashed=True), E("run", "r", dashed=True)])

# Fig 5-1 + Table 5-2: incremental strategies
D["ch05-incremental-strategies"] = dict(items=[
    N("new", "Новые строки из SELECT\n(модель с is_incremental)", 520, 0, "y", 360, 100),
    N("merge", "merge\nupsert по unique_key:\nобновляет и вставляет", 0, 240, "g", 300, 120),
    N("di", "delete+insert\nудаляет совпавшие\nстроки и вставляет заново", 380, 240, "y", 300, 120),
    N("app", "append\nтолько insert,\nunique_key не нужен", 760, 240, "r", 300, 120),
    N("io", "insert_overwrite\nзаменяет партиции целиком\n(BigQuery, Spark)", 1140, 240, "pu", 300, 120),
    N("m2", "В таблице 1, 2.\nПришли 2, 3.\nИтог: 1, 2, 3", 0, 460, "n", 300, 100),
    N("d2", "В таблице 1, 2.\nПришли 2, 3.\nИтог: 1, 2, 3", 380, 460, "n", 300, 100),
    N("a2", "В таблице 1, 2.\nПришли 2, 3.\nИтог: 1, 2, 2, 3", 760, 460, "n", 300, 100),
    N("i2", "Нужна таблица\nс partition_by", 1140, 460, "n", 300, 100),
], edges=[E("new", "merge"), E("new", "di"), E("new", "app"), E("new", "io"),
          E("merge", "m2", dashed=True), E("di", "d2", dashed=True), E("app", "a2", dashed=True), E("io", "i2", dashed=True)])

# Fig 5-2, 5-3: messy vs modular DAG
D["ch05-dag-modular"] = dict(items=[
    Z("Без слоёв: всё читает сырые таблицы", -30, -70, 700, 540),
    N("l_so", "raw_orders", 0, 0, "db", 180, 70), N("l_si", "raw_orderitems", 0, 120, "db", 180, 70),
    N("l_sp", "raw_products", 0, 240, "db", 180, 70), N("l_sc", "raw_customers", 0, 360, "db", 180, 70),
    N("l_fct", "fct_orders", 420, 100, "pu", 180, 70), N("l_dp", "dim_products", 420, 240, "pu", 180, 70),
    N("l_dc", "dim_customers", 420, 360, "pu", 180, 70),
    Z("staging, intermediate, marts", 770, -70, 1060, 540),
    N("r_so", "raw_orders", 800, 0, "db", 180, 70), N("r_si", "raw_orderitems", 800, 120, "db", 180, 70),
    N("r_sp", "raw_products", 800, 240, "db", 180, 70), N("r_sc", "raw_customers", 800, 360, "db", 180, 70),
    N("s_o", "stg_orders", 1050, 0, "g", 180, 70), N("s_i", "stg_orderitems", 1050, 120, "g", 180, 70),
    N("s_p", "stg_products", 1050, 240, "g", 180, 70), N("s_c", "stg_customers", 1050, 360, "g", 180, 70),
    N("int", "int_orders_items_\nproducts_joined", 1300, 150, "y", 200, 80),
    N("r_fct", "fct_orders", 1560, 0, "pu", 180, 70), N("r_dp", "dim_products", 1560, 280, "pu", 180, 70),
    N("r_dc", "dim_customers", 1560, 400, "pu", 180, 70),
], edges=[E("l_so", "l_fct"), E("l_si", "l_fct"), E("l_sp", "l_fct"), E("l_sp", "l_dp"), E("l_sc", "l_dc"),
          E("r_so", "s_o"), E("r_si", "s_i"), E("r_sp", "s_p"), E("r_sc", "s_c"),
          E("s_i", "int"), E("s_p", "int"), E("int", "r_fct"), E("s_o", "r_fct"), E("s_p", "r_dp"), E("s_c", "r_dc")])

if __name__ == "__main__":
    run_all(D)
