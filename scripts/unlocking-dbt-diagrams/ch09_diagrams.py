#!/usr/bin/env python3
"""Chapter 9 (tests) diagrams. Usage: ch09_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# main diagram (idea of the chapter, text of "Types of Testing in dbt" + "Unit Tests"): kinds of tests
D["ch09-test-kinds"] = dict(items=[
    N("dbt", "dbt test\n(и dbt build)", 0, 190, "y", 240, 110),
    N("data", "Data test:\nпроверка данных\nпосле сборки model", 380, 40, "p", 300, 110),
    N("unit", "Unit test:\nпроверка логики SQL\nна заданных строках", 380, 340, "pu", 300, 110),
    N("sing", "Singular test:\nSQL-файл в tests/,\nодин запрос — одна цель", 820, 0, "g", 320, 110),
    N("gen", "Generic test:\nпараметры (model,\ncolumn_name), YAML", 820, 190, "g", 320, 110),
    N("out", "Встроенные: unique,\nnot_null, accepted_values,\nrelationships; свои; пакеты", 1280, 190, "db", 340, 110),
    N("rows", "Данные: сборка → тест\nвозвращает строки-нарушители", 820, 340, "n", 320, 110),
], edges=[E("dbt", "data"), E("dbt", "unit"), E("data", "sing"), E("data", "gen"), E("gen", "out"), E("unit", "rows", dashed=True)])

# Fig 9-2 (idea) + text "Configuring Test Severity": failing rows -> verdict
D["ch09-severity-flow"] = dict(items=[
    N("q", "Запрос теста\nвозвращает\nстроки-нарушители", 0, 110, "db", 260, 110),
    N("cnt", "Считаем строки: N", 380, 110, "y", 220, 110),
    N("ok", "N = 0 (или ниже\nвсех порогов):\npass", 760, 0, "g", 300, 110),
    N("warn", "N выше warn_if\n(по умолчанию 0):\nwarn, сборка идёт", 760, 220, "y", 300, 110),
    N("err", "N выше error_if\n(по умолчанию 0):\nerror, сборка падает", 760, 440, "r", 300, 110),
    N("sev", "severity: warn\nпонижает error до warn", 1200, 330, "pu", 300, 110),
], edges=[E("q", "cnt"), E("cnt", "ok"), E("cnt", "warn"), E("cnt", "err"), E("sev", "err", dashed=True)])

# Fig 9-3..9-6 (idea): tests can sit at several levels of the property files
D["ch09-test-levels"] = dict(items=[
    N("yml", "YAML-файл\nсвойств", 0, 220, "y", 200, 110),
    N("m", "models:\nна model или\nна column", 340, 0, "p", 260, 110),
    N("s", "sources:\nна table или\nна column", 340, 180, "pu", 260, 110),
    N("sd", "seeds:\nна seed или\nна column", 340, 360, "g", 260, 110),
    N("sn", "snapshots:\nна snapshot или\nна column", 340, 540, "db", 260, 110),
    N("t", "data_tests:\nunique, not_null,\nсвои generic test", 760, 270, "n", 280, 130),
    N("sg", "Singular test:\nне в YAML, файл в tests/\nзапускается сам", 760, 520, "g", 280, 110),
], edges=[E("yml", "m"), E("yml", "s"), E("yml", "sd"), E("yml", "sn"),
          E("m", "t"), E("s", "t"), E("sd", "t"), E("sn", "t")])

# text "The AAA pattern" + Example 1
D["ch09-unit-aaa"] = dict(items=[
    N("given", "Arrange: given\nзаданные строки для\nref() и source()", 0, 0, "p", 300, 120),
    N("sql", "Act: dbt подставляет\nзаданные строки вместо\nнастоящих таблиц и\nвыполняет SQL model", 460, 0, "y", 320, 130),
    N("actual", "Фактический\nрезультат", 940, 0, "n", 240, 110),
    N("expect", "Assert: expect\nожидаемые строки", 940, 230, "g", 240, 110),
    N("cmp", "Сравнение:\nсовпало — pass,\nесть diff — fail", 1340, 110, "q", 280, 120),
    N("ov", "overrides:\nis_incremental, vars,\nenv_vars", 460, 230, "pu", 320, 110),
], edges=[E("given", "sql"), E("sql", "actual"), E("actual", "cmp"), E("expect", "cmp"), E("ov", "sql", dashed=True)])

if __name__ == "__main__":
    run_all(D)
