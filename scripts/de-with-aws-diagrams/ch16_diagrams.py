#!/usr/bin/env python3
"""Chapter 16 (modern data platform on AWS) diagrams. Usage: ch16_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# main: five goals of a modern data platform (the idea of the chapter's first part, own summary)
D["ch16-platform-goals"] = dict(items=[
    N("p", "Платформа данных\nна AWS", 520, 0, "pu", 320, 110),
    N("g1", "Гибкая и agile\nлегко добавлять\nновые технологии", 0, 220, "p", 260, 120),
    N("g2", "Масштабируемая\nстарт с MVP,\nрост до сотен TB", 300, 220, "p", 260, 120),
    N("g3", "С governance\nс первого дня,\nчасть MVP", 600, 220, "p", 260, 120),
    N("g4", "Безопасная\nшифрование,\nдоступ, аудит", 900, 220, "p", 260, 120),
    N("g5", "Self-service\nбез тикетов\nк команде платформы", 1200, 220, "p", 260, 120),
    N("h1", "Процесс разработки:\nsprint, не релизы\nна месяцы", 0, 440, "g", 260, 110),
    N("h2", "serverless:\nS3, Kinesis on-demand,\nGlue", 300, 440, "g", 260, 110),
    N("h3", "Федеративный\ngovernance (data mesh):\nобщие + свои правила", 600, 440, "g", 260, 110),
    N("h4", "Шифрование, IAM,\nлоги доступа,\nMacie для PII", 900, 440, "g", 260, 110),
    N("h5", "Документация,\nonboarding доменов,\nкаталог данных", 1200, 440, "g", 260, 110),
], edges=[E("p", "g1"), E("p", "g2"), E("p", "g3"), E("p", "g4"), E("p", "g5"),
          E("g1", "h1"), E("g2", "h2"), E("g3", "h3"), E("g4", "h4"), E("g5", "h5")])

# own: build vs buy vs open source
D["ch16-build-vs-buy"] = dict(items=[
    Z("Купить (Databricks, Snowflake)", 0, 0, 440, 470),
    Z("Собрать из сервисов AWS", 500, 0, 440, 470),
    Z("Open source (SDLF)", 1000, 0, 440, 470),
    N("b1", "Всё интегрировано:\nхранение, движок,\nредактор, сервисы", 40, 60, "p", 360, 100),
    N("b2", "Плюсы: проще старт,\nменьше навыков,\nмультиоблако", 40, 190, "g", 360, 100),
    N("b3", "Минусы: дороже,\nзависимость от вендора\n(горизонт 5-10 лет)", 40, 320, "r", 360, 100),
    N("c1", "S3 + Iceberg, Glue,\nEMR, Athena, Redshift,\nLake Formation, DataZone", 540, 60, "p", 360, 100),
    N("c2", "Плюсы: гибкость,\nниже цена, можно менять\nкомпоненты", 540, 190, "g", 360, 100),
    N("c3", "Минусы: интеграцию\nделает ваша команда,\nнужны dev и DevOps", 540, 320, "r", 360, 100),
    N("d1", "Исходники с GitHub,\nпроект AWS Professional\nServices", 1040, 60, "p", 360, 100),
    N("d2", "Плюсы: зрелая основа,\nшаблоны best practices,\nможно дорабатывать", 1040, 190, "g", 360, 100),
    N("d3", "Минусы: нужен DevOps,\nконнекторы к источникам\nнадо делать самим", 1040, 320, "r", 360, 100),
], edges=[])

# Core SDLF concepts (own scheme of the text)
D["ch16-sdlf-layers"] = dict(items=[
    N("f", "Foundations\nS3, DynamoDB, ELK\nобщие для всех", 0, 40, "pu", 260, 120),
    N("t", "Teams\nресурсы одной\nкоманды или домена", 340, 40, "p", 260, 120),
    N("d", "Datasets\nлогическая группа\nданных", 680, 40, "p", 260, 120),
    N("pl", "Pipelines\nшаги ETL, orchestration\nчерез Step Functions", 1020, 40, "y", 280, 120),
    N("sa", "Stage A\nлёгкое преобразование\nодного файла", 960, 260, "g", 260, 110),
    N("sb", "Stage B\nтяжёлое: join,\nбизнес-логика", 1280, 260, "g", 260, 110),
    N("tr", "Transformations\nSpark-код Glue job\n+ Glue crawler", 1120, 450, "db", 300, 110),
], edges=[E("f", "t"), E("t", "d"), E("d", "pl"), E("pl", "sa"), E("pl", "sb"), E("sa", "sb"), E("sa", "tr"), E("sb", "tr")])

# hands-on: the CI/CD flow of the exercise (the idea of Figures 16.1-16.2 and the steps)
D["ch16-cicd-flow"] = dict(items=[
    N("ide", "Cloud9 IDE\nGlue-скрипт +\nCFN-шаблон", 0, 120, "n", 240, 110),
    N("cc", "CodeCommit\nrepo data-product-film", 400, 120, "pu", 260, 110),
    N("p1", "CodePipeline 1\nкопировать файлы", 780, 0, "y", 260, 100),
    N("p2", "CodePipeline 2\nразвернуть шаблон", 780, 240, "y", 260, 100),
    N("s3", "Amazon S3\nкод Glue job", 1150, 0, "db", 240, 100),
    N("cf", "CloudFormation\nstack", 1150, 240, "db", 240, 100),
    N("gj", "Glue job\nStreaming Views\nby Category", 1540, 120, "g", 260, 110),
], edges=[E("ide", "cc", "git push"), E("cc", "p1"), E("cc", "p2"),
          E("p1", "s3"), E("p2", "cf"), E("s3", "gj", "читает код", dashed=True), E("cf", "gj", "создаёт")])

if __name__ == "__main__":
    run_all(D)
