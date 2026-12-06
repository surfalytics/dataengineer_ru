#!/usr/bin/env python3
"""Chapter 11 (dbt in production) diagrams. Usage: ch11_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 11-1 ... 11-4 (idea): git workflow decides how many environments you need (main diagram)
D["ch11-git-environments"] = dict(items=[
    T("Feature branching: 2 среды", 0, -50, 20, "#1971c2"),
    N("f1", "Ветка feature", 0, 0, "pu", 240, 90),
    N("m1", "Ветка main", 380, 0, "g", 240, 90),
    N("dev1", "Среда development\nкопия prod в\nдругой базе", 0, 160, "y", 240, 110),
    N("prod1", "Среда production\nкод из main", 380, 160, "g", 240, 110),
    T("Gitflow: 3 среды", 0, 400, 20, "#1971c2"),
    N("f2", "Ветка feature", 0, 450, "pu", 240, 90),
    N("d2", "Ветка develop\n(QA, UAT)", 380, 450, "y", 240, 90),
    N("m2", "Ветка main\n(релиз)", 760, 450, "g", 240, 90),
    N("dev2", "Среда development", 0, 610, "y", 240, 90),
    N("qa2", "Среда staging\n(QA, UAT)", 380, 610, "q", 240, 90),
    N("prod2", "Среда production", 760, 610, "g", 240, 90),
], edges=[E("f1", "m1", "merge"), E("f1", "dev1", "", True), E("m1", "prod1", "", True),
          E("f2", "d2", "merge"), E("d2", "m2", "релиз"),
          E("f2", "dev2", "", True), E("d2", "qa2", "", True), E("m2", "prod2", "", True)])

# Table 11-1 and text: dbt open source deployment ladder (simple -> flexible)
D["ch11-deploy-ladder"] = dict(items=[
    T("dbt open source: чем выше ступень, тем больше гибкости и забот", 0, -50, 20, "#1971c2"),
    N("gh", "GitHub Actions\ncron в workflow,\nинфраструктуры нет", 0, 0, "g", 280, 120),
    N("vm", "Виртуальная машина\n+ cron: ВМ надо\nобслуживать", 400, 0, "y", 280, 120),
    N("ct", "Контейнер (Docker)\nв ECS или Kubernetes", 800, 0, "q", 280, 120),
    N("orch", "Платформа оркестрации\n(Airflow и др.) запускает\nконтейнер", 1200, 0, "pu", 300, 120),
    N("start", "Совет авторов:\nначните с GitHub Actions", 0, 230, "g", 280, 100),
    N("skip", "Авторы не советуют:\nВМ почти не даёт гибкости,\nа dbt лёгкий", 400, 230, "r", 280, 100),
    N("when", "Нужно, если dbt запускают\nвнешние события или после него\nидут задачи (обновить BI)", 900, 230, "p", 400, 110),
], edges=[E("gh", "vm"), E("vm", "ct"), E("ct", "orch"), E("start", "gh", "", True),
          E("skip", "vm", "", True), E("when", "orch", "", True)])

# Fig 11-9, 11-10 and text: Slim CI with state comparison
D["ch11-slim-ci"] = dict(items=[
    N("pr", "Открыт\npull request\nв main", 0, 0, "pu", 220, 110),
    N("prod", "manifest.json\nпоследнего prod-запуска", 0, 230, "db", 260, 110),
    N("sel", "state:modified+\nизменённые модели\nи всё ниже", 400, 0, "y", 260, 110),
    N("ci", "CI-среда:\nbuild только выбранного\nв схеме PR", 800, 0, "g", 280, 110),
    N("defer", "--defer: остальные\nref() читают prod", 800, 230, "db", 280, 110),
    N("check", "Статус проверки\nв pull request", 1220, 0, "g", 240, 110),
    N("merge", "Merge в main:\nprod берёт новый код\n(CD)", 1220, 230, "q", 240, 110),
], edges=[E("pr", "sel"), E("prod", "sel", "сравнение"), E("sel", "ci"), E("defer", "ci"),
          E("ci", "check"), E("check", "merge")])

# own (book section "Monitoring and Alerting"): three kinds of monitoring
D["ch11-monitoring"] = dict(items=[
    N("fresh", "Свежесть данных\nsource freshness:\nданных нет, а job зелёный", 0, 0, "y", 300, 120),
    N("qual", "Качество данных\ndata test: данные\nпришли, но неверные", 400, 0, "p", 300, 120),
    N("job", "Результат job\nсбой или опоздание:\nгромкая ошибка", 800, 0, "r", 300, 120),
    N("silent", "Тихие сбои:\nнет ошибки в логе", 200, 230, "n", 300, 90),
    N("loud", "Громкий сбой:\njob упал", 800, 230, "n", 300, 90),
    N("alert", "Alert: Slack, email,\nDatadog, Metaplane;\nPagerDuty только для важного", 1300, 0, "g", 320, 130),
], edges=[E("fresh", "silent", "", True), E("qual", "silent", "", True), E("job", "loud", "", True),
          E("job", "alert", "alert")])

if __name__ == "__main__":
    run_all(D)
