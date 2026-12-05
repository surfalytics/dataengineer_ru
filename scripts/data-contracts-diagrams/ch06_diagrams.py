#!/usr/bin/env python3
"""Chapter 6 (detection and prevention) diagrams. Usage: ch06_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main map of the chapter (detection methods -> violation -> prevention)
D["ch06-overview"] = dict(items=[
    Z("Detection: найти нарушение", -20, -60, 960, 190),
    N("d1", "Code-level detection\nкод, который меняет\ndata asset", 0, 0, "p", 270, 100),
    N("d2", "Data-in-motion detection\nживые данные между\nисточником и целью", 330, 0, "p", 270, 100),
    N("d3", "Historical detection\nстарые данные, которые\nнарушают новые правила", 660, 0, "p", 270, 100),
    N("v", "Нарушение data contract\nнайдено", 330, 190, "r", 270, 90),
    Z("Prevention: не пустить нарушение дальше", -20, 330, 960, 190),
    N("p1", "Version control\nGit хранит spec и\nисторию его изменений", 0, 380, "g", 270, 100),
    N("p2", "CI/CD\nзапускает проверку,\nблокирует merge", 330, 380, "g", 270, 100),
    N("p3", "Monitoring and alerts\nнужные люди узнают\nвовремя", 660, 380, "g", 270, 100),
], edges=[E("d1", "v"), E("d2", "v"), E("d3", "v"), E("v", "p2"),
          E("p1", "p2"), E("p2", "p3")])

# Fig 6-2: write-audit-publish
D["ch06-wap"] = dict(items=[
    N("w1", "Новые данные\nот producer", 0, 0, "n", 220, 100),
    N("w2", "Write\nзапись в staging", 320, 0, "p", 220, 100),
    N("w3", "Audit\nпроверки из\ncontract spec", 640, 0, "y", 220, 100),
    N("w4", "Publish\nproduction для\nconsumer", 1000, 0, "g", 220, 100),
    N("w5", "Dead letter queue\nнарушения ждут\nразбора", 640, 220, "r", 220, 100),
], edges=[E("w1", "w2"), E("w2", "w3"), E("w3", "w4", "прошли"), E("w3", "w5", "не прошли")])

# Fig 6-3 + 6-4: source code flow graph + data lineage = end-to-end lineage
D["ch06-end-to-end"] = dict(items=[
    Z("Source code flow graph: вызовы в коде", -20, -60, 1260, 190),
    N("c1", "frontend.js\n(сбор регистрации)", 0, 0, "pu", 250, 90),
    N("c2", "Обработчик\nна backend", 330, 0, "pu", 250, 90),
    N("c3", "Запись в таблицу\nusers (OLTP)", 660, 0, "pu", 250, 90),
    N("c4", "Job репликации\nв хранилище", 990, 0, "pu", 250, 90),
    Z("Data lineage: путь данных по таблицам", -20, 230, 1260, 190),
    N("t3", "report_a_data\n(отчёт)", 0, 290, "db", 250, 90),
    N("t2", "stg_users\n(после трансформации)", 495, 290, "db", 250, 90),
    N("t1", "raw_users\n(копия из OLTP)", 990, 290, "db", 250, 90),
    T("Вместе это end-to-end lineage: от frontend.js до отчёта шесть рёбер", 0, 450, 20, "#1971c2"),
], edges=[E("c1", "c2"), E("c2", "c3"), E("c3", "c4"), E("c4", "t1"),
          E("t1", "t2"), E("t2", "t3")])

# Fig 6-5: static code analysis in the pull request
D["ch06-sca-flow"] = dict(items=[
    N("s1", "Pull request:\nсобытие signup вместо\nfirst_name и last_name\nпишет full_name", 0, 0, "n", 290, 120),
    N("s2", "CI/CD запускает SCA\nна main и на ветке", 380, 0, "p", 290, 120),
    N("s3", "Сравнение поведения:\nполя события signup\nизменились", 760, 0, "y", 290, 120),
    N("s4", "Контракт signup_events\nтребует first_name\nи last_name", 760, 230, "pu", 290, 120),
    N("s5", "Нарушение: merge\nзаблокирован, оповещение\nотправлено", 380, 230, "r", 290, 120),
], edges=[E("s1", "s2"), E("s2", "s3"), E("s3", "s4"), E("s4", "s5")])

# Fig 6-8: violation monitoring and alert workflow
D["ch06-alert-workflow"] = dict(items=[
    N("b1", "Разработчик\nпушит изменение\nчерез Git", 0, 0, "n", 250, 100),
    N("b2", "Version control\ninterface (GitHub)", 330, 0, "p", 250, 100),
    N("b3", "CI/CD запускает\ndata contract\nworkflow", 660, 0, "g", 250, 100),
    N("b4", "Workflow сверяет\nизменение с\ncontract spec", 990, 0, "y", 250, 100),
    N("c3", "Alerting service:\nкого уведомить,\nберёт из spec", 660, 220, "r", 250, 100),
    N("c4", "Logging service\nпишет логи", 990, 220, "n", 250, 100),
    N("d1", "Комментарий\nв pull request", 330, 440, "r", 250, 100),
    N("d2", "Slack или email\nчерез webhook", 660, 440, "r", 250, 100),
    N("d3", "База логов для\nаналитики", 990, 440, "n", 250, 100),
], edges=[E("b1", "b2"), E("b2", "b3"), E("b3", "b4"), E("b4", "c3", "нарушение"),
          E("b4", "c4"), E("c3", "d1"), E("c3", "d2"), E("c4", "d3")])

if __name__ == "__main__":
    run_all(D)
