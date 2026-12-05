#!/usr/bin/env python3
"""Глава 2 (Trino): диаграммы. Usage: python3 scripts/trino-diagrams/ch02_diagrams.py [name ...]"""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"

# ---------- Путь от нуля до работающего Trino ----------
D["ch02-install-path"] = dict(items=[
    N("start", "Хочу попробовать Trino", 0, 140, "y", 240, 90),
    Z("Вариант 1: Docker", 340, -60, 420, 180),
    N("dock", "docker run\nобразы с готовой\nнастройкой", 380, 10, "p", 340, 90),
    Z("Вариант 2: архив tar.gz", 340, 190, 1200, 260),
    N("java", "JVM (Java)", 380, 270, "p", 200, 90),
    N("tar", "Распаковать\nархив", 680, 270, "p", 200, 90),
    N("etc", "Создать etc:\nconfig, node, jvm,\ncatalog", 980, 270, "p", 240, 90),
    N("run", "bin/launcher run", 1320, 270, "g", 190, 90),
    N("cli", "Trino CLI:\nзапросы к catalog", 1620, 140, "g", 260, 90),
], edges=[E("start", "dock"), E("start", "java"), E("java", "tar"), E("tar", "etc"),
          E("etc", "run"), E("dock", "cli"), E("run", "cli")])

# ---------- Каталог установки ----------
D["ch02-install-dir"] = dict(items=[
    N("root", "Каталог установки\ntrino-server-NNN", 0, 180, "y", 280, 100),
    N("lib", "lib\nJAR-файлы сервера", 480, -60, "p", 320, 90),
    N("plugins", "plugins\nconnector и другие\nплагины", 480, 80, "p", 320, 100),
    N("bin", "bin\nlauncher: start, stop,\nrestart, status", 480, 230, "p", 320, 100),
    N("etc", "etc\nнастройки: создаёт\nпользователь", 480, 390, "g", 320, 100),
    N("var", "var\nлоги и данные узла;\nвозникает при старте", 480, 550, "p", 320, 100),
    T("Лучше вынести var за каталог установки: логи переживут обновление.", 0, 700, 20, GRAY),
], edges=[E("root", "lib"), E("root", "plugins"), E("root", "bin"), E("root", "etc"), E("root", "var")])

# ---------- Файл свойств -> catalog -> имя таблицы ----------
D["ch02-catalog-file"] = dict(items=[
    N("file", "etc/catalog/sitehive.properties\nconnector.name=hive", 0, 100, "y", 400, 110),
    N("cat", "catalog\nsitehive\n(имя = имя файла)", 560, 100, "g", 280, 110),
    N("sch", "schema web\n(база Hive)", 1000, 100, "p", 240, 110),
    N("tbl", "таблица clicks", 1400, 100, "p", 240, 110),
    T("Полное имя таблицы: sitehive.web.clicks (catalog.schema.table)", 0, 300, 22, GRAY),
], edges=[E("file", "cat", "имя файла"), E("cat", "sch", "connector"), E("sch", "tbl")])

if __name__ == "__main__":
    run_all(D)
