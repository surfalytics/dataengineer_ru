#!/usr/bin/env python3
"""Chapter 1 (business problem statement) diagrams. Usage: ch01_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: data -> information -> knowledge -> insight (main diagram)
D["ch01-data-to-knowledge"] = dict(items=[
    N("raw", "Сырые данные\nзначения без\nсмысла", 0, 0, "n", 270, 110),
    N("inf", "Информация\nданные + семантика\nи контекст", 330, 0, "p", 270, 110),
    N("kn", "Знание\nфакты + время + причина,\nпочему это истина", 660, 0, "pu", 290, 110),
    N("ins", "Вывод\nрешение для\nбизнеса", 1010, 0, "g", 270, 110),
    N("keep", "Что хранить рядом с данными:\nсемантику, lineage, связи с понятиями,\nвременные ряды, контекст", 330, 230, "y", 620, 110),
    N("bad", "Без контекста:\nложные факты, data swamp,\nневерные решения", 330, 450, "r", 620, 110),
], edges=[E("raw", "inf"), E("inf", "kn"), E("kn", "ins"),
          E("keep", "inf", dashed=True), E("keep", "kn", dashed=True),
          E("keep", "bad", "если не хранить", dashed=True)])

# own: customer_value drift (both anti-patterns)
D["ch01-customer-value-drift"] = dict(items=[
    N("v1", "Ранние годы\ncustomer_value =\nобщая сумма покупок", 0, 0, "p", 290, 120),
    N("v2", "Позже\ncustomer_value =\ntotal_spending -\ntotal_returns", 470, 0, "pu", 290, 130),
    N("v3", "Ещё позже\ncustomer_value =\npredicted_lifetime_value\n(ML-модель)", 940, 0, "p", 330, 140),
    N("doc", "Документацию\nникто не обновил", 470, 230, "y", 290, 90),
    N("ds", "Новый data scientist\nберёт поле для\nсегментации", 940, 230, "n", 330, 110),
    N("bad", "Результат:\nценные клиенты прошлых лет\nнедооценены, новые\nпереоценены", 940, 420, "r", 330, 140),
], edges=[E("v1", "v2", "формула\nменяется"), E("v2", "v3", "формула\nменяется"),
          E("doc", "v2", dashed=True), E("v3", "ds"), E("ds", "bad")])

# own: Gartner DataOps five capabilities
D["ch01-dataops-capabilities"] = dict(items=[
    N("do", "DataOps\nпо Gartner", 0, 150, "n", 220, 110),
    N("o", "Оркестрация\nрасписание, логи, lineage,\nоповещения", 300, 0, "p", 330, 100),
    N("ob", "Наблюдаемость\nмониторинг, скорость,\nстоимость, impact", 300, 130, "pu", 330, 100),
    N("env", "Окружения\nIaC, ресурсы,\nдоступы", 300, 260, "db", 330, 100),
    N("dep", "Развёртывание\nверсии, согласования,\nCI/CD", 680, 65, "g", 330, 100),
    N("tst", "Тесты\nпроверки, скрипты,\nданные для тестов", 680, 195, "y", 330, 100),
    N("res", "Эффект: команда\nв 10 раз продуктивнее\n(прогноз Gartner к 2025)", 1060, 130, "g", 300, 110),
], edges=[E("do", "o"), E("do", "ob"), E("do", "env"),
          E("o", "dep", head=False), E("ob", "dep", head=False), E("env", "tst", head=False),
          E("dep", "res"), E("tst", "res")])

if __name__ == "__main__":
    run_all(D)
