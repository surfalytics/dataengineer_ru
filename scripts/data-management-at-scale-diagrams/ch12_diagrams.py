#!/usr/bin/env python3
"""Chapter 12 (putting theory into practice) diagrams. Usage: ch12_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- main: three phases of the data journey ----------
D["ch12-phases"] = dict(items=[
    N("p1", "1. Opportunistic:\nзадаём направление", 0, 0, "p", 300, 90),
    N("p2", "2. Transformation:\nстроим фундамент", 360, 0, "pu", 300, 90),
    N("p3", "3. Optimization:\nпрофессионализируем", 720, 0, "g", 300, 90),
    N("a1", "Один простой use case,\n1-2 источника, один\nlanding zone, lakehouse", 0, 160, "y", 300, 110),
    N("a2", "Больше доменов, blueprints,\nmetadata-driven pipelines,\nмониторинг, первые правила", 360, 160, "y", 300, 110),
    N("a3", "Self-service, MDM,\nreal-time, output ports,\nорганы управления", 720, 160, "y", 300, 110),
    N("r1", "Центральная команда\nделает и учит", 0, 340, "q", 300, 90),
    N("r2", "Центральная команда\nучит и ставит границы", 360, 340, "q", 300, 90),
    N("r3", "Работа переходит\nв доменные команды", 720, 340, "q", 300, 90),
], edges=[E("p1", "p2"), E("p2", "p3"),
          E("p1", "a1"), E("p2", "a2"), E("p3", "a3"),
          E("a1", "r1"), E("a2", "r2"), E("a3", "r3")])

# ---------- Figure 12-1: initial lakehouse ----------
D["ch12-first-lakehouse"] = dict(items=[
    N("src", "Системы-источники\nдомена", 0, 0, "p", 300, 90),
    N("ing", "Сервисы интеграции\nцентральной платформы", 360, 0, "pu", 300, 90),
    N("br", "Bronze:\nсырые данные", 720, 0, "y", 300, 90),
    N("go", "Gold: готовые\nк использованию данные", 0, 180, "g", 300, 90),
    N("si", "Silver:\nпромежуточные данные", 360, 180, "y", 300, 90),
    N("cat", "Data catalog:\nсканирует все слои,\nнастраивает платформа", 720, 180, "pu", 300, 100),
    N("dp", "Data product\nдля других доменов", 0, 360, "g", 300, 90),
    N("gov", "Центральная команда:\nконфигурация каталога\nи lineage", 360, 360, "q", 300, 100),
], edges=[E("src", "ing"), E("ing", "br"), E("br", "si"), E("si", "go"),
          E("go", "dp"), E("cat", "si", dashed=True), E("gov", "si", dashed=True)])

# ---------- Figure 12-6: DataOps pipeline ----------
D["ch12-dataops-pipeline"] = dict(items=[
    N("s1", "1. Сбор: функция\nзапускает pipeline,\nпишет в observability store", 0, 0, "p", 300, 100),
    N("s2", "2. Проверить\nисточник", 360, 0, "p", 300, 100),
    N("s3", "3. Копия из landing\narea в Bronze", 720, 0, "p", 300, 100),
    N("s4", "4. Notebook обновляет\nсхемы и внешние\nтаблицы", 1080, 0, "p", 300, 100),
    N("s8", "8. Успех: запустить\ndata catalog", 0, 180, "g", 300, 100),
    N("s7", "7. Сообщить\nпотребителям", 360, 180, "g", 300, 100),
    N("s6", "6. Обновить запись\nв observability store", 720, 180, "g", 300, 100),
    N("s5", "5. Batch job: проверки\nкачества и преобразования", 1080, 180, "y", 300, 100),
    N("repo", "Code repository: код, конфигурация, схемы и шаблоны всех шагов", 0, 360, "pu", 1380, 80),
], edges=[E("s1", "s2"), E("s2", "s3"), E("s3", "s4"), E("s4", "s5"),
          E("s5", "s6"), E("s6", "s7"), E("s7", "s8")])

# ---------- Figure 12-7: CI/CD promotion ----------
D["ch12-cicd-branches"] = dict(items=[
    N("f", "Feature branch", 0, 0, "p", 210, 80),
    N("pr", "Pull request", 270, 0, "p", 210, 80),
    N("dev", "Ветка и среда\ndevelopment", 540, 0, "y", 210, 80),
    N("tst", "Ветка и среда\ntesting", 810, 0, "y", 210, 80),
    N("prd", "Ветка и среда\nproduction", 1080, 0, "g", 210, 80),
    N("c1", "Unit-тесты\nразработчика", 0, 150, "q", 210, 80),
    N("c2", "Ревью коллег", 270, 150, "q", 210, 80),
    N("c3", "CI/CD: integration\nи unit-тесты", 540, 150, "q", 210, 80),
    N("c4", "Проверка клиентами\nи пользователями", 810, 150, "q", 210, 80),
    N("c5", "Одобрение, затем\nавто-релиз", 1080, 150, "q", 210, 80),
], edges=[E("f", "pr"), E("pr", "dev"), E("dev", "tst"), E("tst", "prd"),
          E("f", "c1", dashed=True), E("pr", "c2", dashed=True), E("dev", "c3", dashed=True),
          E("tst", "c4", dashed=True), E("prd", "c5", dashed=True)])

if __name__ == "__main__":
    run_all(D)
