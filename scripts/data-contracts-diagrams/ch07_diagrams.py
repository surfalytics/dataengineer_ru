#!/usr/bin/env python3
"""Chapter 7 (implementing data contracts) diagrams. Usage: ch07_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 7-3: the data contract workflow in the repo (main diagram)
D["ch07-four-components"] = dict(items=[
    T("Четыре компонента в репозитории: от таблицы до комментария в pull request", 0, -50, 22, "#1971c2"),
    N("a", "A. data asset\nтаблица object_images\n(миграция Alembic)", 0, 0, "db", 270, 120),
    N("b", "B. contract definition\nJSON-файл контракта\nс владельцем", 310, 0, "p", 270, 120),
    N("c", "C. detection\nсравнение каталога\nи контракта", 620, 0, "pu", 270, 120),
    N("d", "D. prevention\nunit test в CI/CD\nна pull request", 930, 0, "y", 270, 120),
    N("m", "Метаданные таблицы\n(information_schema)", 0, 220, "n", 270, 100),
    N("v", "Список нарушений", 620, 220, "r", 270, 100),
    N("pr", "Комментарий\nв pull request", 930, 220, "r", 270, 100),
], edges=[E("a", "b"), E("b", "c"), E("c", "d"),
          E("a", "m"), E("m", "c", dashed=True), E("c", "v"), E("d", "pr")])

# Fig 7-5: detection in three steps
D["ch07-detection"] = dict(items=[
    T("Detection в три шага: что есть, что обещано, чем отличаются", 0, -50, 22, "#1971c2"),
    N("s1", "Шаг 1. Каталог:\nколонки и типы\nиз information_schema", 0, 0, "db", 270, 120),
    N("s2", "Шаг 2. Контракты:\nвсе JSON-файлы\nиз папки контрактов", 0, 200, "p", 270, 120),
    N("cmp", "Шаг 3. Сравнение\nпо table и column\n(left join)", 340, 100, "pu", 270, 120),
    N("cov", "Покрытие:\nактив из контракта\nне найден в каталоге", 680, 0, "r", 300, 120),
    N("vio", "Нарушения:\nколонки, типы,\nNULL и ключи", 680, 200, "r", 300, 120),
], edges=[E("s1", "cmp"), E("s2", "cmp"), E("cmp", "cov"), E("cmp", "vio")])

# Fig 7-4, 7-6, 7-8: CI flow
D["ch07-ci-flow"] = dict(items=[
    T("Что происходит после push в ветку с pull request", 0, -50, 22, "#1971c2"),
    N("g1", "GitHub Actions:\njob test", 0, 0, "n", 230, 100),
    N("g2", "Docker Compose:\ndocker-compose.test.yml", 270, 0, "n", 230, 100),
    N("g3", "postgres 17:\nпроверка «healthy»", 540, 0, "db", 230, 100),
    N("g4", "devcontainer:\nPython и пакеты", 810, 0, "p", 230, 100),
    N("g5", "Alembic:\nmigrate в Postgres", 810, 190, "p", 230, 100),
    N("g6", "unit test:\nпокрытие и нарушения", 540, 190, "pu", 230, 100),
    N("g7", "test_output.log", 270, 190, "y", 230, 100),
    N("g8", "Тест упал: лог\nидёт комментарием\nв pull request", 0, 190, "r", 230, 100),
], edges=[E("g1", "g2"), E("g2", "g3"), E("g3", "g4"), E("g4", "g5"),
          E("g5", "g6"), E("g6", "g7"), E("g7", "g8")])

# Violation scenario (own diagram)
D["ch07-scenario"] = dict(items=[
    T("Сценарий: от нарушения контракта до безопасного изменения", 0, -50, 22, "#1971c2"),
    N("p1", "1. Запрос:\nнормализовать\nobject_images", 0, 0, "n", 230, 110),
    N("p2", "2. Меняем миграцию,\nпересоздаём базу", 270, 0, "p", 230, 110),
    N("p3", "3. unit test падает:\nнет primary_image,\nнет additional_images", 540, 0, "r", 230, 110),
    N("p4", "4. Ищем владельца\nпо контракту\nи говорим с ним", 810, 0, "y", 230, 110),
    N("p5", "5. Решение:\nстарую таблицу не\nтрогать месяц", 810, 190, "y", 230, 110),
    N("p6", "6. Новая таблица\nobject_images_\nnormalized\nи её контракт", 540, 190, "pu", 230, 120),
    N("p7", "7. Миграция\nсоздаёт таблицу", 270, 190, "p", 230, 110),
    N("p8", "8. Тесты зелёные,\nревью, merge", 0, 190, "g", 230, 110),
], edges=[E("p1", "p2"), E("p2", "p3"), E("p3", "p4"), E("p4", "p5"),
          E("p5", "p6"), E("p6", "p7"), E("p7", "p8")])

if __name__ == "__main__":
    run_all(D)
