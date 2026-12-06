#!/usr/bin/env python3
"""Chapter 12 (dbt Mesh) diagrams. Usage: ch12_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own (section "What Is Data Mesh?" + feature list): four principles of Data Mesh and the dbt Mesh features behind them
D["ch12-mesh-overview"] = dict(items=[
    T("Принципы Data Mesh", 0, -50, 22, "#1971c2"),
    T("Что для них даёт dbt Mesh", 560, -50, 22, "#1971c2"),
    N("p1", "Данные принадлежат\nдоменным командам", 0, 0, "p", 340, 110),
    N("p2", "Данные как продукт", 0, 170, "p", 340, 110),
    N("p3", "Платформа\nсамообслуживания", 0, 340, "p", 340, 110),
    N("p4", "Федеративное\nуправление", 0, 510, "p", 340, 110),
    N("f1", "groups и access:\nвладелец и границы моделей", 560, 0, "g", 400, 110),
    N("f2", "contracts и model versions:\nстабильный интерфейс", 560, 170, "g", 400, 110),
    N("f3", "cross-project ref и\ndependencies.yml, общий lineage", 560, 340, "g", 400, 110),
    N("f4", "Правила на всех проектах:\naccess, contracts, deprecation_date", 560, 510, "g", 400, 110),
], edges=[E("p1", "f1"), E("p2", "f2"), E("p3", "f3"), E("p4", "f4")])

# Table 12-1 (idea): who can ref a model at each access level
D["ch12-access-levels"] = dict(items=[
    T("Уровень access у модели  ->  кто может сделать на неё ref", 0, -50, 20, "#1971c2"),
    N("priv", "private (по умолчанию)", 0, 0, "r", 300, 100),
    N("prot", "protected", 0, 190, "y", 300, 100),
    N("pub", "public", 0, 380, "g", 300, 100),
    N("who1", "Только модели той же группы\n(group), даже внутри проекта", 520, 0, "n", 420, 100),
    N("who2", "Любая модель того же проекта\nи пакета, в том числе\nдругой группы", 520, 190, "n", 420, 100),
    N("who3", "Модели других проектов\nтого же аккаунта dbt Platform\n(cross-project ref)", 520, 380, "n", 420, 100),
    T("access решает, кто может сделать ref в dbt.\nПрава на данные в хранилище он не выдаёт.", 0, 540, 18, "#e03131"),
], edges=[E("priv", "who1"), E("prot", "who2"), E("pub", "who3")])

# Figure 12-4 (idea): cross-project reference Sales -> Finance
D["ch12-cross-project-ref"] = dict(items=[
    Z("Проект Sales (upstream)", -40, -80, 380, 460),
    Z("Проект Finance (downstream)", 880, -80, 420, 460),
    N("stg", "stg_orders\n(private, группа sales)", 0, 0, "n", 300, 110),
    N("orders", "orders\naccess: public\ncontract: enforced", 0, 230, "g", 300, 120),
    N("dep", "dependencies.yml:\nprojects:\n  - name: sales", 920, 0, "y", 340, 110),
    N("rev", "stg_revenue:\nref('sales', 'orders')", 920, 230, "pu", 340, 120),
], edges=[E("stg", "orders"), E("orders", "rev", "ref('sales','orders')"), E("dep", "rev")])

# Figure 12-6 (idea): two versions of one model live side by side
D["ch12-model-versions"] = dict(items=[
    T("Модель orders в проекте Sales", 0, -50, 20, "#1971c2"),
    T("Потребители", 700, -50, 20, "#1971c2"),
    N("v1", "orders v1\norder_date\ndeprecation_date: 2027-06-30", 0, 0, "y", 340, 120),
    N("v2", "orders v2 (latest_version)\npurchased_at, source_channel", 0, 220, "g", 340, 120),
    N("c1", "Marketing:\nref('orders', v=1)\nещё не перешла", 700, 0, "n", 320, 120),
    N("c2", "Finance:\nref('orders', v=2)", 700, 220, "pu", 320, 120),
    N("del", "После миграции\nv1 удаляют", 0, 440, "r", 340, 100),
    T("Хорошая практика: всегда указывать версию в ref(). Тогда новая версия не сломает потребителя.", 0, 580, 18, "#868e96"),
], edges=[E("v1", "c1"), E("v2", "c2"), E("v1", "v2", "", True), E("v2", "del", "", True)])

if __name__ == "__main__":
    run_all(D)
