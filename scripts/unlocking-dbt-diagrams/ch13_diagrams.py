#!/usr/bin/env python3
"""Chapter 13 (semantic layer) diagrams. Usage: ch13_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Main idea of the chapter (intro): metric spaghetti vs one definition
D["ch13-metric-spaghetti"] = dict(items=[
    T("Без semantic layer: логика метрики лежит в каждом инструменте", 0, -50, 20, "#c92a2a"),
    N("wh1", "Хранилище\nданных", 0, 150, "db", 240, 110),
    N("fin", "Excel (финансы):\nформула своя\nMRR = 1,2 млн", 420, 0, "r", 300, 110),
    N("sales", "BI (продажи):\nзапрос свой\nMRR = 1,3 млн", 420, 150, "r", 300, 110),
    N("ds", "Notebook:\nещё одна версия\nMRR = 1,25 млн", 420, 300, "r", 300, 110),
    T("С semantic layer: одно определение, один ответ", 0, 510, 20, "#2b8a3e"),
    N("wh2", "Хранилище\nданных", 0, 660, "db", 240, 110),
    N("sl", "Semantic layer:\nметрика MRR\nописана один раз", 420, 660, "g", 300, 110),
    N("bi", "BI, Excel, notebook:\nвсе берут одну\nметрику", 900, 660, "g", 300, 110),
], edges=[E("wh1", "fin"), E("wh1", "sales"), E("wh1", "ds"), E("wh2", "sl"), E("sl", "bi")])

# Architecture of the dbt Semantic Layer (section "The Semantic Layer Architecture")
D["ch13-architecture"] = dict(items=[
    T("Открытый код dbt-core: определить и проверить метрики локально", 0, -60, 18, "#2b8a3e"),
    T("Только dbt Platform", 1140, -60, 18, "#862e9c"),
    N("yaml", "Ваш проект dbt:\nsemantic models\nи metrics в YAML", 0, 0, "y", 260, 110),
    N("dsi", "dbt Semantic Interfaces:\nстандарт описаний,\nсобирает semantic manifest", 380, 0, "pu", 280, 110),
    N("mf", "MetricFlow:\nчитает manifest,\nстроит SQL запроса", 780, 0, "g", 260, 110),
    N("svc", "Service Layer и\nSemantic Layer APIs:\nприём запросов", 1140, 0, "p", 260, 110),
    N("tools", "BI, Sheets,\nPython, приложения", 1520, 0, "n", 260, 110),
    N("wh", "Хранилище данных:\nвыполняет SQL", 780, 240, "db", 260, 100),
], edges=[E("yaml", "dsi"), E("dsi", "mf"), E("mf", "svc"), E("svc", "tools"), E("mf", "wh")])

# Semantic model anatomy (Listing 13-1, "Entities, Dimensions, and Measures")
D["ch13-semantic-model"] = dict(items=[
    N("model", "dbt model\nfct_orders\n(таблица в хранилище)", 0, 150, "db", 260, 110),
    N("ent", "entities (существительные)\norder: primary\ncustomer: foreign", 420, 0, "pu", 320, 110),
    N("dim", "dimensions (прилагательные)\norder_status: categorical\nordered_at: time", 420, 150, "y", 320, 110),
    N("mea", "measures (глаголы)\norders = sum(1)\nagg + expr", 420, 300, "g", 320, 110),
    N("join", "customer: foreign здесь,\nprimary в dim_customers:\njoin строится сам", 900, 0, "n", 320, 110),
    N("met", "metric:\nnumber_of_orders\nимя, label, filter", 900, 225, "p", 320, 110),
], edges=[E("model", "ent"), E("model", "dim"), E("model", "mea"), E("ent", "join"), E("dim", "met"), E("mea", "met")])

# Metric types (section "The Final Product: Metrics")
D["ch13-metric-types"] = dict(items=[
    N("meas", "measure:\norders = sum(1)", 0, 190, "g", 240, 100),
    N("simple", "simple:\nnumber_of_orders,\ncompleted_orders (filter)", 380, 190, "g", 300, 110),
    N("ratio", "ratio:\ncancelled_orders /\nnumber_of_orders", 820, 0, "y", 300, 110),
    N("derived", "derived:\ngross - discount\n= net_order_value", 820, 160, "y", 300, 110),
    N("cum", "cumulative:\nзаказы с начала года\n(grain_to_date: year)", 820, 320, "pu", 300, 110),
    N("conv", "conversion:\nкорзина -> заказ\nпо entity в окне времени", 820, 480, "p", 300, 110),
], edges=[E("meas", "simple"), E("simple", "ratio"), E("simple", "derived"), E("simple", "cum"), E("simple", "conv")])

if __name__ == "__main__":
    run_all(D)
