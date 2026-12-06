#!/usr/bin/env python3
"""Chapter 12 (Amazon QuickSight) diagrams. Usage: ch12_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- main: from data source to reader (Figures 12.4, 12.5, 12.15) ----------
D["ch12-quicksight-flow"] = dict(items=[
    N("s1", "Базы и хранилища:\nRDS, Redshift, Athena", 0, 0, "db", 300, 90),
    N("s2", "Файлы: CSV, JSON, XLSX\n(загрузка или S3)", 360, 0, "db", 300, 90),
    N("s3", "SaaS-приложения:\nSalesforce, Jira, GitHub", 720, 0, "db", 300, 90),
    N("ds", "Dataset: join, фильтры,\nвычисляемые поля\n(SPICE или direct query)", 300, 190, "y", 420, 110),
    N("an", "Analysis: автор собирает\nsheets и visuals", 300, 390, "p", 420, 90),
    N("dash", "Dashboard: опубликованный\nanalysis", 300, 570, "g", 420, 90),
    N("o1", "Читатели\nв консоли QuickSight", 0, 760, "pu", 300, 90),
    N("o2", "Встраивание в сайт\nили приложение", 360, 760, "pu", 300, 90),
    N("o3", "PDF-отчёты\nпо расписанию", 720, 760, "pu", 300, 90),
], edges=[E("s1", "ds"), E("s2", "ds"), E("s3", "ds"), E("ds", "an"), E("an", "dash"),
          E("dash", "o1"), E("dash", "o2"), E("dash", "o3")])

# ---------- SPICE vs direct query ----------
D["ch12-spice-vs-direct"] = dict(items=[
    Z("Direct query", -20, -50, 480, 640),
    N("l1", "Читатель открывает\ndashboard", 0, 0, "p", 440, 90),
    N("l2", "QuickSight идёт в источник\nпри каждом открытии", 0, 170, "p", 440, 90),
    N("l3", "Плюс: свежие данные.\nМинус: задержка, нагрузка на базу,\nплата за каждый запрос", 0, 340, "y", 440, 110),
    N("l4", "Подходит: небольшая команда,\nданные нужны прямо сейчас", 0, 510, "g", 440, 90),
    Z("SPICE", 520, -50, 480, 640),
    N("r1", "Источник данных", 540, 0, "db", 440, 90),
    N("r2", "Импорт в SPICE: refresh\nпо расписанию или по API", 540, 170, "p", 440, 90),
    N("r3", "Читатель берёт данные\nиз памяти SPICE", 540, 340, "y", 440, 90),
    N("r4", "Подходит: данные меняются раз в сутки,\nмного читателей", 540, 510, "g", 440, 90),
], edges=[E("l1", "l2"), E("l2", "l3"), E("l3", "l4"),
          E("r1", "r2"), E("r2", "r3"), E("r3", "r4")])

# ---------- where to prepare data ----------
D["ch12-where-to-transform"] = dict(items=[
    N("q1", "Набор данных нужен\nне только в QuickSight?", 300, 0, "y", 420, 90),
    N("a", "Готовить снаружи:\nGlue DataBrew или Glue Studio", 0, 190, "g", 400, 90),
    N("q2", "Правки простые, а данные\nне для важных решений?", 540, 190, "y", 440, 90),
    N("b", "Готовить в QuickSight:\nполя, типы, фильтры", 360, 400, "g", 320, 90),
    N("c", "Формальный pipeline:\nкод-ревью и change control", 720, 400, "g", 300, 90),
    T("Нужно ещё договориться, какие правки разрешены аналитикам", 100, 560, 18, "#868e96"),
], edges=[E("q1", "a"), E("q1", "q2"), E("q2", "b"), E("q2", "c")])

# ---------- QuickSight Q: topic lifecycle ----------
D["ch12-q-topics"] = dict(items=[
    N("a1", "Готовый analysis\nили dashboard", 0, 0, "p", 300, 90),
    N("a2", "Automated Data Preparation:\nполя, названия, форматы", 360, 0, "y", 300, 90),
    N("topic", "Q Topic", 720, 0, "g", 300, 90),
    N("u1", "Пользователь задаёт вопрос\nтекстом", 720, 170, "pu", 300, 90),
    N("u2", "Ответ: график\nили таблица", 720, 340, "pu", 300, 90),
    N("m", "Summary и User activity:\nоценки, вопросы без ответа", 360, 340, "q", 300, 90),
    N("fix", "Автор добавляет синонимы\nи правит поля", 360, 170, "q", 300, 90),
], edges=[E("a1", "a2"), E("a2", "topic"), E("topic", "u1"), E("u1", "u2"),
          E("u2", "m"), E("m", "fix"), E("fix", "topic")])

if __name__ == "__main__":
    run_all(D)
