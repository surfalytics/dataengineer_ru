#!/usr/bin/env python3
"""Chapter 1 (Introduction to dbt) diagrams. Usage: ch01_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 1-2 (redrawn): steps of an ELT warehouse build; dbt is only the transform part (main diagram)
D["ch01-elt-stack"] = dict(items=[
    N("src", "Источники:\nбазы, SaaS, файлы", 0, 0, "n", 260, 110),
    N("load", "Загрузчик (не dbt):\nFivetran, Airflow,\nоблачные сервисы", 380, 0, "y", 280, 110),
    N("raw", "Сырые данные\nв хранилище:\nих не меняют", 780, 0, "db", 260, 110),
    N("stg", "dbt: staging\nчистка, типы,\nincremental", 1160, 0, "g", 260, 110),
    N("mod", "dbt: модели\nпод аналитику\nи ML", 1160, 230, "g", 260, 110),
    N("test", "dbt: проверки\nданных (tests)", 780, 230, "g", 260, 110),
    N("dep", "Развёртывание (CI/CD)\nи документация:\ndbt docs", 380, 230, "g", 280, 110),
    N("use", "Потребители:\nBI, аналитики,\ndata science", 0, 230, "pu", 260, 110),
], edges=[E("src", "load"), E("load", "raw"), E("raw", "stg"), E("stg", "mod"),
          E("mod", "test"), E("test", "dep"), E("dep", "use")])

# Fig 1-5 + "Project Structure": default folders of a dbt project
D["ch01-project-folders"] = dict(items=[
    T("Зелёное: пишете вы. Серое: создаёт dbt", 0, -50, 20, "#1971c2"),
    N("models", "models/\nSELECT-модели:\nstaging, intermediate, marts", 0, 0, "g", 320, 110),
    N("seeds", "seeds/\nмаленькие CSV\nсо справочниками", 400, 0, "g", 320, 110),
    N("snapshots", "snapshots/\nистория изменений\n(как SCD2)", 800, 0, "g", 320, 110),
    N("macros", "macros/\nJinja-функции\nдля повторного кода", 0, 190, "g", 320, 110),
    N("tests", "tests/\nSQL-проверки\nданных", 400, 190, "g", 320, 110),
    N("analyses", "analyses/\nзапросы вне модели:\nкомпилируются, не запускаются", 800, 190, "g", 320, 110),
    N("pkgs", "dbt_packages/\nпакеты после\ndbt deps", 0, 380, "n", 320, 110),
    N("target", "target/\ncompiled, run,\nmanifest.json, run_results.json", 400, 380, "n", 320, 110),
    N("logs", "logs/\nлоги запусков:\nошибки и предупреждения", 800, 380, "n", 320, 110),
], edges=[])

if __name__ == "__main__":
    run_all(D)
