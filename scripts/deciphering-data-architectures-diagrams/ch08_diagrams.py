#!/usr/bin/env python3
"""Chapter 8 (data modeling) diagrams. Usage: ch08_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}
BLUE, GRAY, GREEN = "#1971c2", "#495057", "#2f9e44"

# ---------- main: map of models ----------
D["ch08-models-map"] = dict(items=[
    T("Три способа хранить данные: от записи к чтению", 0, -50, 22, BLUE),
    N("n3", "Реляционная модель\n3NF\nмало повторов, много JOIN", 0, 0, "p", 300, 120),
    N("dv", "Data Vault\nhub, link, satellite\nмежду 3NF и звездой", 450, 0, "pu", 300, 120),
    N("star", "Dimensional modeling\nstar schema\nбыстрые запросы", 900, 0, "g", 300, 120),
    T("Два способа построить хранилище и общий язык для источников", 0, 200, 22, BLUE),
    N("cdm", "Common data model\nобщая схема для\nразных источников", 0, 250, "y", 300, 120),
    N("inm", "Подход Inmon\nсначала EDW в 3NF,\nпотом data marts", 450, 250, "q", 300, 120),
    N("kim", "Подход Kimball\nсначала data marts,\nсвязь через conformed dimensions", 900, 250, "q", 300, 120),
], edges=[E("n3", "dv"), E("dv", "star")])

# ---------- Fig 8-2/8-3/8-4: relational vs star ----------
D["ch08-relational-vs-star"] = dict(items=[
    Z("Реляционная модель (3NF): данные в одном месте, запрос идёт по цепочке JOIN", -30, -20, 1290, 260),
    N("cu", "customer", 0, 60, "p", 240, 100),
    N("so", "sales_order", 330, 60, "p", 240, 100),
    N("pr", "product", 660, 60, "p", 240, 100),
    N("ca", "category", 990, 60, "p", 240, 100),
    T("Название категории хранится один раз. Чтобы получить его для заказа, нужны 3 JOIN.", 0, 190, 18, GRAY),
    Z("Star schema: в центре таблица фактов, вокруг неё измерения", -30, 290, 1290, 600),
    N("dd", "dim_date", 480, 350, "g", 260, 100),
    N("dp", "dim_product\ncategory_name внутри", 60, 520, "g", 260, 100),
    N("fs", "fact_sales\nключи измерений + числа", 480, 520, "y", 260, 100),
    N("dc", "dim_customer\nсо SCD", 900, 520, "g", 260, 100),
    N("ds", "dim_store", 480, 690, "g", 260, 100),
    T("Категория повторяется в каждой строке товара (denormalization). Нужен 1 JOIN на измерение.", 0, 820, 18, GRAY),
], edges=[E("so", "cu"), E("so", "pr"), E("pr", "ca"),
          E("fs", "dd"), E("fs", "dp"), E("fs", "dc"), E("fs", "ds")])

# ---------- Fig 8-6: data vault ----------
D["ch08-data-vault"] = dict(items=[
    T("Data Vault: три вида таблиц", 0, -50, 22, BLUE),
    N("hc", "hub_customer\nбизнес-ключ клиента", 0, 0, "pu", 280, 110),
    N("lk", "link_order\nсвязь клиента и товара\n(внешние ключи на hub)", 420, 0, "y", 280, 110),
    N("hp", "hub_product\nбизнес-ключ товара", 840, 0, "pu", 280, 110),
    N("sc", "satellite клиента\nатрибуты и история", 0, 230, "g", 280, 110),
    N("sl", "satellite связи\nатрибуты заказа", 420, 230, "g", 280, 110),
    N("sp", "satellite товара\nатрибуты и история", 840, 230, "g", 280, 110),
    T("Hub хранит ключи, link хранит связи, satellite хранит описания и изменения во времени.", 0, 380, 18, GRAY),
], edges=[E("lk", "hc"), E("lk", "hp"), E("sc", "hc"), E("sl", "lk"), E("sp", "hp")])

# ---------- Fig 8-7/8-8/8-9: Inmon, Kimball, hybrid ----------
D["ch08-inmon-kimball"] = dict(items=[
    T("Inmon (сверху вниз): hub-and-spoke", 0, -45, 20, BLUE),
    N("i1", "Источники\nOLTP", 0, 0, "p", 220, 100),
    N("i2", "Staging\nбез очистки", 300, 0, "p", 220, 100),
    N("i3", "CIF / EDW\natomic, 3NF", 600, 0, "pu", 220, 100),
    N("i4", "Dependent\ndata marts", 900, 0, "g", 220, 100),
    N("i5", "Cubes и отчёты", 1200, 0, "y", 220, 100),
    T("Kimball (снизу вверх): DW bus", 0, 215, 20, BLUE),
    N("k1", "Источники\nOLTP", 0, 260, "p", 220, 100),
    N("k2", "Staging\nбез очистки", 300, 260, "p", 220, 100),
    N("k3", "Independent data marts\n+ conformed dimensions\n(DW bus)", 600, 260, "g", 220, 100),
    N("k5", "Cubes и отчёты", 900, 260, "y", 220, 100),
    T("Гибрид: Inmon + Kimball + mirrored OLTP", 0, 475, 20, BLUE),
    N("h1", "Источники\nOLTP", 0, 520, "p", 220, 100),
    N("h2", "Staging +\nmirrored OLTP", 300, 520, "p", 220, 100),
    N("h3", "CIF\natomic, 3NF", 600, 520, "pu", 220, 100),
    N("h4", "Independent\ndimensional marts", 900, 520, "g", 220, 100),
    N("h5", "Cubes и отчёты", 1200, 520, "y", 220, 100),
], edges=[E("i1", "i2"), E("i2", "i3"), E("i3", "i4"), E("i4", "i5"),
          E("k1", "k2"), E("k2", "k3"), E("k3", "k5"),
          E("h1", "h2"), E("h2", "h3"), E("h3", "h4"), E("h4", "h5")])

if __name__ == "__main__":
    run_all(D)
