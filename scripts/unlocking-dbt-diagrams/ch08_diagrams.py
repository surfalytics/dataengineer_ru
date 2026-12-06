#!/usr/bin/env python3
"""Chapter 8 (hooks) diagrams. Usage: ch08_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Main diagram (own): kinds of hooks and where each one runs
D["ch08-hook-kinds"] = dict(items=[
    N("start", "on-run-start:\nодин раз в начале\nзапуска", 0, 0, "y", 260, 110),
    N("pre", "pre-hook:\nперед каждым узлом\n(model, seed, snapshot)", 400, 0, "pu", 280, 110),
    N("node", "Сборка узла", 820, 0, "g", 220, 110),
    N("post", "post-hook:\nпосле узла", 1180, 0, "pu", 240, 110),
    N("end", "on-run-end:\nодин раз в конце,\nдаже после ошибок", 1560, 0, "y", 280, 110),
    N("ro", "dbt run-operation:\nзапускает один макрос,\nмодели и хуки не нужны", 400, 260, "p", 320, 110),
    N("cfg", "Где задаётся:\nconfig модели, YAML,\ndbt_project.yml", 880, 260, "n", 300, 110),
], edges=[E("start", "pre"), E("pre", "node"), E("node", "post"), E("post", "end"),
          E("ro", "cfg", dashed=True)])

# Fig 8-1, 8-2 (idea): roles, pre-hook swap and masking
D["ch08-roles-masking"] = dict(items=[
    T("1. pre-hook меняет роль перед моделью (Figure 8-1)", 0, -50, 20, "#1971c2"),
    N("tr", "Роль Transformer:\nвидит данные заказов,\nне видит HR", 0, 0, "g", 280, 110),
    N("hrr", "Роль HR_Transformer:\nвидит только HR-данные", 0, 200, "pu", 280, 110),
    N("hook", "pre-hook:\nuse role HR_Transformer", 460, 100, "y", 280, 110),
    N("hrm", "HR-модели\n(папка marts/hr)", 920, 100, "db", 260, 110),
    T("2. post-hook вешает маску на таблицу (Figure 8-2)", 0, 400, 20, "#1971c2"),
    N("tbl", "dim_employees:\nfull_name, SSN,\ndate_of_birth", 0, 450, "db", 280, 110),
    N("pol", "post-hook:\nset masking policy\nhr_sensitive_mask", 460, 450, "y", 280, 110),
    N("full", "HR_Analytics:\nвидит значения", 920, 450, "g", 260, 100),
    N("mask", "Analytics:\nвидит ********", 920, 600, "r", 260, 100),
], edges=[E("tr", "hook", dashed=True), E("hook", "hrm"), E("hrr", "hook", dashed=True),
          E("tbl", "pol"), E("pol", "full"), E("pol", "mask")])

# Fig 8-3: order of operations
D["ch08-hook-order"] = dict(items=[
    N("s0", "1. Хуки пакетов\nи ваши on-run-start", 0, 0, "y", 260, 100),
    N("s1", "2. pre-hook\nиз YAML", 380, 0, "pu", 220, 100),
    N("s2", "3. pre-hook\nиз config модели", 720, 0, "pu", 240, 100),
    N("s3", "4. Сборка узла", 1080, 0, "g", 220, 100),
    N("s4", "5. post-hook\nиз YAML", 1420, 0, "pu", 220, 100),
    N("s5", "6. post-hook\nиз config модели", 1760, 0, "pu", 260, 100),
    N("s6", "7. on-run-end:\nвсегда", 1760, 240, "y", 260, 100),
    N("fail", "Узел упал:\npost-hook не запускаются", 1080, 240, "r", 300, 100),
    N("why", "YAML разбирается раньше\nузлов, поэтому его хуки\nидут первыми", 380, 240, "n", 300, 100),
], edges=[E("s0", "s1"), E("s1", "s2"), E("s2", "s3"), E("s3", "s4"), E("s4", "s5"),
          E("s5", "s6"), E("s3", "fail", dashed=True), E("fail", "s6", dashed=True),
          E("why", "s1", dashed=True)])

# Own: logging of results
D["ch08-run-log"] = dict(items=[
    N("a", "on-run-start:\ncreate_logs_table\n(если таблицы нет)", 0, 0, "y", 280, 110),
    N("b", "Узлы запуска:\nmodel, seed, test", 440, 0, "g", 260, 110),
    N("c", "on-run-end:\nцикл по results,\nпо всем узлам", 860, 0, "y", 300, 110),
    N("d", "insert_log_records:\nrun_query на каждый узел", 1320, 0, "pu", 300, 110),
    N("t", "Таблица dbt_logs:\ninvocation_id, node_unique_id,\nnode_type, result_status,\nstarted_at, completed_at", 1320, 240, "db", 320, 130),
    N("e", "Упавший узел тоже в results:\nстрока со статусом error", 860, 240, "r", 300, 110),
], edges=[E("a", "b"), E("b", "c"), E("c", "d"), E("d", "t"), E("e", "c", dashed=True)])

if __name__ == "__main__":
    run_all(D)
