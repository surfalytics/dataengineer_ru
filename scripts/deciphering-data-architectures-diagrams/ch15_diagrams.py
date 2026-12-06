#!/usr/bin/env python3
"""Chapter 15 (People and Processes) diagrams. Usage: ch15_diagrams.py [name ...]  (no args = all)
The chapter has no figures in the book: all four diagrams are our own."""
from excb import N, E, Z, T, run_all

D = {}

# ---------- roles for MDW / data fabric / lakehouse ----------
cw = 300
cols = [
    ("Строят", "p", ["Архитектор данных\nвыбирает технологии и правила", "Инженер данных\nстроит и тестирует ELT", "DBA\nбэкапы, скорость, стабильность"]),
    ("Используют", "g", ["Аналитик данных\nотчёты и дашборды", "Data scientist\nмодели и A/B-тесты", "Бизнес-аналитик\nтребования и проверка выводов"]),
    ("Следят за данными", "y", ["Data steward\nкачество, доступ, правила", "Менеджер data governance\nполитики для всей компании", "Менеджер качества данных\nметрики и правила качества", "Офицер по приватности\nзакон и инциденты"]),
    ("Координируют", "pu", ["Менеджер проекта /\nscrum master\nсроки, блокеры, риски"]),
]
items, edges = [], []
for c, (title, k, roles) in enumerate(cols):
    x = c * (cw + 40)
    items.append(N(f"t{c}", title, x, 0, k, cw, 60))
    for r, txt in enumerate(roles):
        items.append(N(f"r{c}{r}", txt, x, 110 + r * 130, "n", cw, 100))
    edges.append(E(f"t{c}", f"r{c}0"))
    for r in range(1, len(roles)):
        edges.append(E(f"r{c}{r-1}", f"r{c}{r}"))
D["ch15-roles-mdw"] = dict(items=items, edges=edges)

# ---------- data mesh: three kinds of teams ----------
D["ch15-mesh-teams"] = dict(items=[
    N("plat", "Команда self-serve data platform\n\nархитектор data mesh и платформы,\nplatform / DevOps / DataOps engineer,\nUX-дизайнер, поддержка", 0, 0, "p", 420, 190),
    N("gov", "Команда federated computational governance\n\nlead и специалисты по governance,\nприватность, безопасность, качество,\nпредставитель домена, DataOps", 520, 0, "y", 460, 190),
    N("d1", "Команда домена A\ndata product owner, инженер,\nаналитик, data steward", 0, 340, "g", 300, 130),
    N("d2", "Команда домена B\ndata product owner, инженер,\nаналитик, data steward", 340, 340, "g", 300, 130),
    N("d3", "Команда домена C\ndata product owner, инженер,\nаналитик, data steward", 680, 340, "g", 300, 130),
    T("Платформа даёт инструменты, governance даёт чертежи правил. Данные как продукт делают сами домены.", 0, 520, 18),
], edges=[E("plat", "d1", "инфраструктура"), E("plat", "d2"), E("gov", "d2", "чертежи правил"), E("gov", "d3")])

# ---------- map of the 15 pitfalls ----------
pg = [
    ("Сроки и деньги", "r", ["Руководство считает BI «лёгким»", "Дедлайн задан заранее", "Бюджет урезают посреди проекта", "Слишком много или мало дизайна"]),
    ("Требования и отчёты", "y", ["Слишком много требований", "Слишком мало требований", "Отчёты без проверки цифр", "Хранилище копирует источник", "Медленные отчёты"]),
    ("Консультанты", "q", ["Неопытная компания", "Работу уводят оффшору", "Проект отдан целиком", "Знания не вернулись в компанию"]),
    ("Выбор и общение", "pu", ["Не тот инструмент", "ИТ и бизнес не понимают друг друга"]),
]
items, edges = [], []
for c, (title, k, ps) in enumerate(pg):
    x = c * 330
    items.append(N(f"g{c}", title, x, 0, k, 290, 60))
    for r, txt in enumerate(ps):
        items.append(N(f"p{c}{r}", txt, x, 110 + r * 100, "n", 290, 70))
    edges.append(E(f"g{c}", f"p{c}0"))
    for r in range(1, len(ps)):
        edges.append(E(f"p{c}{r-1}", f"p{c}{r}"))
D["ch15-pitfalls-map"] = dict(items=items, edges=edges)

# ---------- tips for success ----------
D["ch15-tips"] = dict(items=[
    N("a1", "Не жалеть вложений\nи нанять эксперта по архитектуре", 0, 0, "p", 340, 90),
    N("a2", "Найти спонсора проекта", 0, 140, "p", 340, 90),
    N("a3", "План на 80% загрузки:\n20% — отпуск, встречи, учёба", 0, 280, "p", 340, 90),
    N("c", "Проект,\nкоторый принимают\nпользователи", 460, 110, "g", 260, 150),
    N("b1", "Привлечь пользователей\nи обучить их", 840, 0, "y", 340, 90),
    N("b2", "Показывать результат\nчасто: быстрые победы", 840, 140, "y", 340, 90),
    N("b3", "Добавить новое в отчёты,\nне копировать старые", 840, 280, "y", 340, 90),
    N("b4", "Прототип отчётов\nсобирают сами пользователи", 840, 420, "y", 340, 90),
], edges=[E("a1", "c"), E("a2", "c"), E("a3", "c"), E("b1", "c"), E("b2", "c"), E("b3", "c"), E("b4", "c")])

if __name__ == "__main__":
    run_all(D)
