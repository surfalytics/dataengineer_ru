#!/usr/bin/env python3
"""Chapter 17 (Wrapping Up) diagrams. Usage: ch17_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- main: teams and environments (Figures 17.1, 17.2) ----------
D["ch17-teams-environments"] = dict(items=[
    N("pl", "Центральная команда платформы:\nбизнес-каталог, шаблоны CloudFormation,\nCodeBuild, CodeDeploy, CodePipeline", 330, 0, "y", 500, 120),
    Z("Один домен данных: три окружения, у каждого свой аккаунт AWS", -40, 230, 1380, 300),
    N("dev", "Dev\nразработка и первые тесты\nGlue, EMR, MWAA", 0, 300, "p", 320, 130),
    N("qa", "Test / QA\nавтоматические тесты\nна копии инфраструктуры", 500, 300, "p", 320, 130),
    N("prod", "Production\nрабочие pipeline\nи data product", 1040, 300, "g", 300, 130),
    T("Команды домена: ingestion, transform, организация данных, потребление. В малом домене их заменяет один дата-инженер.", -30, 570, 18, "#868e96"),
], edges=[E("pl", "dev"), E("pl", "qa"), E("pl", "prod"),
          E("dev", "qa", "выкладка"), E("qa", "prod", "после тестов")])

# ---------- Netflix: VPC Flow Logs and two SQS queues (Figure 17.3) ----------
D["ch17-netflix-two-queues"] = dict(items=[
    N("vpc", "VPC Flow Logs", 0, 0, "db", 300, 90),
    N("s3", "S3 в центральном\nаккаунте", 380, 0, "db", 300, 90),
    N("eb", "Правило EventBridge:\nфайл записан, размер", 760, 0, "y", 300, 90),
    N("q1", "SQS 1:\nсообщение на каждый файл", 1140, 0, "q", 300, 90),
    N("l1", "Lambda 1: собирает горсть\nфайлов по размеру", 1140, 200, "p", 300, 90),
    N("q2", "SQS 2:\nсообщение на горсть", 760, 200, "q", 300, 90),
    N("l2", "Lambda 2: берёт список\nфайлов из сообщения", 380, 200, "p", 300, 90),
    N("glue", "Glue: Spark job\nдобавляет данные приложений", 0, 200, "g", 300, 90),
    N("o1", "S3: обогащённые\nфайлы", 0, 400, "db", 300, 90),
    N("o2", "OpenSearch Service:\nпоиск по логам", 380, 400, "db", 300, 90),
    T("Схема примерная: Netflix не раскрыл точную архитектуру.", 0, 540, 18, "#868e96"),
], edges=[E("vpc", "s3"), E("s3", "eb"), E("eb", "q1"), E("q1", "l1"), E("l1", "q2"),
          E("q2", "l2"), E("l2", "glue"), E("glue", "o1"), E("glue", "o2")])

# ---------- Spotify Wrapped: data stories in Bigtable ----------
D["ch17-spotify-stories"] = dict(items=[
    N("src", "История прослушиваний\nпользователей\nза 10 лет", 0, 170, "db", 340, 110),
    N("j1", "Job: top artist", 480, 0, "p", 340, 90),
    N("j2", "Job: top track", 480, 170, "p", 340, 90),
    N("j3", "Job: top genre,\nновое или старое", 480, 340, "p", 340, 90),
    N("bt", "Bigtable: строка на пользователя,\nколонка на каждую data story\nи каждый год", 960, 160, "y", 360, 130),
    N("fin", "Итоги десятилетия:\nагрегаты прямо из Bigtable", 1460, 170, "g", 340, 110),
    T("Каждая data story считается отдельной job. Jobs идут параллельно.", 480, 480, 18, "#868e96"),
], edges=[E("src", "j1"), E("src", "j2"), E("src", "j3"),
          E("j1", "bt"), E("j2", "bt"), E("j3", "bt"), E("bt", "fin")])

# ---------- cleanup of an AWS account ----------
D["ch17-account-cleanup"] = dict(items=[
    N("bd", "Billing console:\nDashboard, прогноз, Cost trend\nпо пяти главным сервисам", 380, 0, "p", 340, 110),
    N("bl", "Bills: расходы\nпо сервисам", 380, 190, "p", 340, 90),
    N("cl", "Аккаунт не нужен:\nroot user, Account, Close account.\n90 дней на возврат", 1000, 190, "n", 340, 110),
    N("rs", "Redshift Serverless:\nудалить workgroup, потом\nnamespace, в каждом Region", 0, 380, "g", 320, 120),
    N("rds", "RDS: удалить\nsnapshots", 400, 380, "g", 320, 120),
    N("qs", "QuickSight: отменить\nподписку", 800, 380, "g", 320, 120),
    N("al", "Billing alarm в CloudWatch:\nсигнал о превышении лимита", 380, 580, "y", 340, 100),
], edges=[E("bd", "bl"), E("bl", "rs"), E("bl", "rds"), E("bl", "qs"),
          E("bl", "cl", dashed=True),
          E("rs", "al"), E("rds", "al"), E("qs", "al")])

if __name__ == "__main__":
    run_all(D)
