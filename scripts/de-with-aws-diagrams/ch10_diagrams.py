#!/usr/bin/env python3
"""Chapter 10 (orchestrating the data pipeline) diagrams. Usage: ch10_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 10.1: a simple DAG
D["ch10-dag"] = dict(items=[
    N("a", "A", 0, 110, "p", 160, 90),
    N("b", "B", 320, 0, "p", 160, 90),
    N("c", "C", 320, 220, "p", 160, 90),
    N("f", "F", 640, 0, "g", 160, 90),
    N("d", "D", 640, 220, "y", 160, 90),
    N("e", "E", 960, 220, "g", 160, 90),
    T("A завершился: стартуют B и C", 0, -50, 18, "#495057"),
    T("D ждёт и B, и C", 640, 340, 18, "#495057"),
    T("Стрелка из F обратно в A запрещена: это был бы цикл", 0, 400, 18, "#c92a2a"),
], edges=[E("a", "b"), E("a", "c"), E("b", "f"), E("b", "d"), E("c", "d"), E("d", "e")])

# own: three ways to start a pipeline
D["ch10-triggers"] = dict(items=[
    T("По расписанию", -20, -45, 20, "#1971c2"),
    N("s1", "Таймер:\nкаждый день в 6:00", 0, 0, "p", 280, 100),
    N("s2", "Pipeline запускается\nв любом случае", 520, 0, "g", 300, 100),
    T("По событию", -20, 175, 20, "#1971c2"),
    N("e1", "Файл появился\nв бакете S3", 0, 220, "p", 280, 100),
    N("e2", "EventBridge:\nправило по шаблону", 400, 220, "y", 280, 100),
    N("e3", "Pipeline стартует\nсразу после файла", 800, 220, "g", 300, 100),
    T("По manifest-файлу", -20, 395, 20, "#1971c2"),
    N("m1", "Сотни CSV\n(события игнорируем)", 0, 440, "n", 280, 100),
    N("m2", "Последним приходит\nmanifest.json", 400, 440, "y", 280, 100),
    N("m3", "Pipeline: проверка файлов\nпо manifest, потом\nодин Parquet", 860, 440, "g", 340, 120),
], edges=[E("s1", "s2", "cron"), E("e1", "e2"), E("e2", "e3"), E("m1", "m2"), E("m2", "m3", "событие")])

# Fig 10.2: sample state machine
D["ch10-sample-state-machine"] = dict(items=[
    N("t1", "Task:\nLambda проверяет\nmanifest", 0, 100, "p", 240, 110),
    N("t2", "Task:\nGlue job, CSV\nв Parquet", 320, 100, "p", 240, 110),
    N("t3", "Task:\nGlue Crawler\nобновляет каталог", 640, 100, "p", 240, 110),
    Z("Parallel state", 960, -10, 300, 330),
    N("p1", "Lambda: сводка\nв DynamoDB", 990, 40, "pu", 240, 100),
    N("p2", "Glue job: загрузка\nв Redshift", 990, 190, "pu", 240, 100),
    N("c", "Choice:\nвсё\nуспешно?", 1420, 80, "y", 220, 150, "diamond"),
    N("ok", "Success", 1800, 0, "g", 200, 90),
    N("nt", "Task:\nLambda шлёт\nуведомление", 1800, 160, "r", 240, 100),
    N("fl", "Fail", 2180, 160, "r", 180, 90),
], edges=[E("t1", "t2"), E("t2", "t3"), E("t3", "p1"), E("t3", "p2"), E("p1", "c"), E("p2", "c"),
          E("c", "ok", "да"), E("c", "nt", "нет"), E("nt", "fl")])

# Fig 10.6 + our view of the trigger: the hands-on pipeline
D["ch10-hands-on-pipeline"] = dict(items=[
    Z("AWS Step Functions: ProcessFilesStateMachine", 640, -70, 1180, 520),
    N("s3", "S3 Clean Zone:\nновый объект\nв chapter10/", 0, 40, "p", 200, 110),
    N("eb", "EventBridge:\nправило\nObject Created", 320, 40, "y", 200, 110),
    N("ck", "Task:\nCheck File\nExtension", 700, 40, "p", 200, 110),
    N("ch", "Choice:\nрасширение\n.csv?", 1020, 20, "y", 200, 150, "diamond"),
    N("pr", "Task:\nProcess CSV", 1340, 40, "p", 200, 110),
    N("ok", "Succeed", 1640, 40, "g", 140, 110),
    N("ps", "Pass:\nInvalid File Ext", 1020, 300, "n", 200, 110),
    N("sn", "Task:\nSNS Publish", 1340, 300, "r", 200, 110),
    N("fl", "Fail", 1640, 300, "r", 140, 110),
], edges=[E("s3", "eb"), E("eb", "ck"), E("ck", "ch"), E("ch", "pr", ".csv"), E("pr", "ok"),
          E("ch", "ps", "иначе"), E("ps", "sn"), E("pr", "sn", "Catch"), E("sn", "fl")])

if __name__ == "__main__":
    run_all(D)
