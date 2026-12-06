#!/usr/bin/env python3
"""Chapter 3 (setting up a dbt project) diagrams. Usage: ch03_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own (book section "Comparing Open Source dbt and the dbt Platform", Table 3-1): the choice
D["ch03-core-or-platform"] = dict(items=[
    N("q", "Как запускать dbt?", 0, 170, "y", 240, 100),
    N("core", "dbt Core\nбесплатный, открытый.\nИнфраструктуру ведёте вы", 420, 0, "pu", 320, 120),
    N("plat", "dbt Platform\nSaaS: IDE, job, Catalog,\nAPI, права доступа", 420, 340, "g", 320, 120),
    N("c_yes", "Подходит, если: команда\nзнает git и терминал,\nнужен полный контроль,\nхватает одного трансформа", 900, 0, "pu", 360, 130),
    N("p_yes", "Подходит, если: нет времени\nна инфраструктуру, команда\nбольшая, нужны governance\nи расширенные функции", 900, 340, "g", 360, 130),
], edges=[E("q", "core"), E("q", "plat"), E("core", "c_yes"), E("plat", "p_yes")])

# own (book section "Installing dbt Core" + "Initializing a dbt Core Project"): the path
D["ch03-core-setup-flow"] = dict(items=[
    N("py", "Python и git\nуже установлены", 0, 0, "n", 240, 100),
    N("venv", "python3 -m venv\nи активация\nокружения", 340, 0, "y", 240, 100),
    N("pip", "pip install\ndbt-<адаптер>", 680, 0, "pu", 240, 100),
    N("init", "dbt init:\nкаркас проекта\nи profiles.yml", 1020, 0, "g", 240, 100),
    N("debug", "dbt debug:\nпроверка файлов\nи подключения", 1360, 0, "g", 240, 100),
    N("docker", "Docker: образ dbt,\nпроект и profiles.yml\nмонтируются в контейнер", 340, 230, "db", 300, 110),
    N("git", "Клон dbt-core с GitHub:\nесли хотите\nвносить вклад в dbt", 780, 230, "db", 300, 110),
], edges=[E("py", "venv"), E("venv", "pip"), E("pip", "init"), E("init", "debug")])

# Fig 3-5 (idea) + text: three steps of a dbt Platform project
D["ch03-platform-setup"] = dict(items=[
    N("name", "1. Имя проекта", 0, 0, "y", 240, 90),
    N("env", "2. Хранилище и среда\nразработки: учётные\nданные, schema, threads", 360, 0, "pu", 300, 110),
    N("repo", "3. Репозиторий:\nуправляемый, по git-URL\nили GitHub, GitLab,\nAzure DevOps", 780, 0, "db", 300, 120),
    N("init", "Initialize dbt project\nв Studio IDE:\nпапки и dbt_project.yml", 1200, 0, "g", 300, 110),
    N("push", "Commit and Push:\nкаркас попадает\nв репозиторий", 1620, 0, "g", 280, 110),
], edges=[E("name", "env"), E("env", "repo"), E("repo", "init"), E("init", "push")])

# Fig 3-6, 3-7: models directory, with the masterdata folder
D["ch03-models-structure"] = dict(items=[
    N("models", "models/", 560, 0, "n", 240, 70),
    N("stg", "staging/\nпо одной папке\nна каждый источник", 0, 190, "y", 280, 110),
    N("int", "intermediate/\nпо отделам:\nint_finance_...", 380, 190, "pu", 280, 110),
    N("marts", "marts/\nпо отделам:\nfinance, operations", 760, 190, "g", 280, 110),
    N("md", "masterdata/\nобщие измерения:\ndim_customers", 1140, 190, "p", 280, 110),
    N("stg_f", "crm/\nstg_crm_customers\n\nfurniture_mart/\nstg_furniture_mart_orders", 0, 400, "y", 280, 150),
    N("int_f", "finance/\nint_finance_orders_paid", 380, 400, "pu", 280, 150),
    N("marts_f", "finance/fct_revenue\n\noperations/\nfct_orders_by_status", 760, 400, "g", 280, 150),
    N("md_f", "dim_customers:\nодна запись клиента\nдля всех mart", 1140, 400, "p", 280, 150),
], edges=[E("models", "stg"), E("models", "int"), E("models", "marts"), E("models", "md"),
          E("stg", "stg_f"), E("int", "int_f"), E("marts", "marts_f"), E("md", "md_f")])

if __name__ == "__main__":
    run_all(D)
