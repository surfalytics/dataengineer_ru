#!/usr/bin/env python3
"""Глава 6: логическая архитектура. Usage: ch06_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Запись из зоны потребления в gold: не напрямую, а через очередь и bulk merge
D["ch06-writeback"] = dict(items=[
    N("gold", "Gold\nединый источник\nправды", 0, 0, "g", 240, 110),
    N("silver", "Silver\nread-only клон\ndata gold", 420, 0, "p", 240, 110),
    N("ana", "Аналитическое\nпространство\nпотребителя", 840, 0, "pu", 240, 110),
    N("merge", "Bulk merge\nв gold", 0, 240, "g", 240, 110),
    N("queue", "Очередь\nтранзакционных\nизменений", 420, 240, "y", 240, 110),
], edges=[E("gold", "silver", "клон"), E("silver", "ana", "чтение,\nобогащение"),
          E("silver", "queue", "изменения"), E("queue", "merge", "пачками"),
          E("merge", "gold")])

# Два способа дать данные потребителю: into и through
D["ch06-into-through"] = dict(items=[
    Z("Into: данные копируют в зону потребления", -30, -50, 1260, 230),
    Z("Through: данные читают на месте через зону потребления", -30, 230, 1260, 230),
    N("a1", "Silver и gold\nв своих зонах", 0, 20, "p", 260, 110),
    N("a2", "Копия или клон\nв consumption zone\n(синхронизация)", 460, 20, "pu", 260, 110),
    N("a3", "BI, OLAP, big data,\nML, граф (LPG)", 920, 20, "g", 260, 110),
    N("b1", "Bronze, silver\nи gold на месте", 0, 300, "p", 260, 110),
    N("b2", "Доступ через\nconsumption zone\n(права, read-only)", 460, 300, "pu", 260, 110),
    N("b3", "Поиск метаданных,\nsemantic, knowledge\nbase, security", 920, 300, "g", 260, 110),
], edges=[E("a1", "a2", "sync"), E("a2", "a3"), E("b1", "b2", "доступ"), E("b2", "b3")])

# Multi-cloud: стыкуем облака только по краям архитектуры
D["ch06-multicloud-edges"] = dict(items=[
    Z("Облако A: всё внутри одного облака", 400, -50, 380, 200),
    Z("Облако B: всё внутри одного облака", 400, 270, 380, 200),
    N("ing", "Ingestion zone\n(общий край)", 0, 130, "q", 240, 110),
    N("ca", "Transformation\nоблака A", 470, 0, "p", 240, 110),
    N("cb", "Transformation\nоблака B", 470, 320, "g", 240, 110),
    N("con", "Consumption zone\n(общий край)", 1000, 130, "pu", 240, 110),
], edges=[E("ing", "ca"), E("ing", "cb"), E("ca", "con"), E("cb", "con"),
          E("ca", "cb", "связь сервис к сервису:\nдорого и хрупко", dashed=True)])

if __name__ == "__main__":
    run_all(D)
