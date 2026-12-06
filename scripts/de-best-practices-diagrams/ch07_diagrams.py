#!/usr/bin/env python3
"""Chapter 7 (physical architecture) diagrams. Usage: ch07_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# main: from conceptual to physical, three pillars, handoff to operations
D["ch07-physical-overview"] = dict(items=[
    N("c", "Концептуальная\nархитектура:\ncapabilities", 0, 0, "n", 300, 120),
    N("l", "Логическая\nархитектура: функции\nи blueprint-ы", 400, 0, "p", 300, 120),
    N("p", "Физическая архитектура:\nформальное состояние\nas-is", 800, 0, "pu", 300, 120),
    N("t", "Технологии:\nразвёрнутые сервисы\nи конфигурации", 0, 260, "db", 340, 120),
    N("pr", "Процессы:\nITIL, релизы,\nизменения, инциденты", 380, 260, "y", 340, 120),
    N("pe", "Люди и роли:\nархитектор, главный\nинженер, SRE", 760, 260, "g", 340, 120),
    N("ops", "Передача операционным командам:\nrunbook, дашборд функций (зелёный, жёлтый, красный),\nактуальная диаграмма as-is и учёт стоимости", 0, 520, "r", 1100, 130),
], edges=[E("c", "l"), E("l", "p"),
          E("p", "t"), E("p", "pr"), E("p", "pe"),
          E("t", "ops"), E("pr", "ops"), E("pe", "ops")])

# environments: delivery chain plus special environments
D["ch07-environments"] = dict(items=[
    N("dev", "Среда разработки\nодна на команду,\nnightly check-in", 0, 0, "n", 270, 130),
    N("sit", "Среда интеграции\nstress, security,\nоперационная\nготовность", 330, 0, "p", 270, 130),
    N("uat", "UAT / pre-production\nзеркало production,\nтесты NFR", 660, 0, "pu", 270, 130),
    N("prod", "Production\nSLA-тесты и\ndata contracts\nв реальном времени", 990, 0, "g", 270, 130),
    T("Переключение blue/green между средами интеграции, UAT и production", 0, 160, 18, "#495057"),
    N("ha", "High availability\ncross region и/или\ncross availability zone,\nавтоматический failover", 330, 300, "db", 270, 140),
    N("cold", "Cold / warm production\nготов к включению\nза время MTTR", 660, 300, "y", 270, 140),
    N("for", "Forensic / audit\nурезанная green-копия,\nнагрузка уходит на blue", 990, 300, "r", 270, 140),
], edges=[E("dev", "sit"), E("sit", "uat"), E("uat", "prod"),
          E("prod", "ha"), E("prod", "cold"), E("prod", "for")])

# green -> yellow -> red and the ITIL processes that cover each state
D["ch07-itil-states"] = dict(items=[
    N("g", "Зелёный:\nSLA и data contract\nвыполняются", 0, 0, "g", 300, 110),
    N("y", "Жёлтый:\nпоказатель близок\nк нарушению", 400, 0, "y", 300, 110),
    N("r", "Красный:\nSLA нарушен,\nпотребитель видит сбой", 800, 0, "r", 300, 110),
    N("rel", "Release и change management:\nрелиз с откатом на\nпоследнее хорошее состояние,\nRFC и цепочка согласований", 0, 230, "p", 300, 150),
    N("pm", "Problem management:\nпорог в мониторинге, SRE\nдействуют заранее, апдейт\nпотребителям каждые 20 минут", 400, 230, "pu", 300, 150),
    N("im", "Incident management:\nбыстро восстановить\nсервис, держать\nMTBF и MTTR", 800, 230, "db", 300, 150),
    N("bl", "Найдена root cause:\nновая задача в backlog\nкак OKR для исправления", 400, 470, "n", 300, 110),
], edges=[E("g", "y"), E("y", "r"),
          E("rel", "g", dashed=True), E("pm", "y", dashed=True), E("im", "r", dashed=True),
          E("pm", "bl")])

# roles: three leaders around the teams
D["ch07-roles"] = dict(items=[
    N("ea", "Enterprise Architect\nчто, как и когда\nпоставлять; roadmap\nпод стратегию и OKR", 0, 0, "pu", 340, 150),
    N("ce", "Chief Engineer\nвидение продукта,\nархитектура решения,\nответственность тимлидов", 400, 0, "p", 340, 150),
    N("sre", "SRE\nNFR, runbook,\nтехнический долг,\nпредупреждает о рисках", 800, 0, "g", 340, 150),
    N("team", "Cross-functional feature teams (squads):\nсамоорганизуются и реализуют OKR", 200, 300, "n", 740, 110),
    N("bau", "Команды поддержки (business as usual):\nработают после окончания проекта", 200, 520, "y", 740, 110),
], edges=[E("ea", "team"), E("ce", "team"), E("sre", "team"),
          E("team", "bau", dashed=True)])

if __name__ == "__main__":
    run_all(D)
