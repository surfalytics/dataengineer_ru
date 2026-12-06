#!/usr/bin/env python3
"""Chapter 7 (transformations for analytics) diagrams. Usage: ch07_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- main: transformations between zones of the data lake ----------
D["ch07-zones-flow"] = dict(items=[
    N("land", "landing zone:\nсырые данные", 0, 0, "p", 280, 100),
    N("clean", "clean zone:\nданные в Parquet", 460, 0, "g", 280, 100),
    N("cur", "curated zone:\nнаборы под задачу", 1000, 0, "y", 280, 100),
    N("cons", "Потребители:\nBI, ad hoc, ML", 1480, 0, "pu", 280, 100),
    N("n1", "Сначала PII:\nтокенизация, хеширование\nили замена на ######", 0, 230, "q", 280, 120),
    N("n2", "Формат Parquet,\npartitioning, очистка,\nCDC: текущее состояние", 460, 230, "q", 280, 120),
    N("n3", "Денормализация, обогащение,\nпредагрегация, метаданные\nиз аудио и картинок", 920, 230, "q", 280, 120),
    T("Общие шаги: бизнес-смысл не нужен", 380, 400, 18, "#2f9e44"),
    T("Бизнес-шаги: нужна задача потребителя", 1000, 400, 18, "#e03131"),
], edges=[E("land", "clean", "подготовка"), E("clean", "cur", "бизнес-логика"), E("cur", "cons"),
          E("land", "n1", dashed=True), E("clean", "n2", dashed=True), E("cur", "n3", dashed=True)])

# ---------- Parquet and partitioning ----------
D["ch07-parquet-partition"] = dict(items=[
    N("csv", "CSV: значения\nлежат по строкам", 0, 0, "r", 260, 90),
    N("pq", "Parquet: значения по столбцам, сжатие,\nметаданные: схема, min/max, число строк", 460, 0, "g", 480, 100),
    N("q1", "Запрос читает только нужные\nстолбцы и пропускает куски по min/max", 200, 230, "y", 340, 100),
    N("q2", "count(*) берётся из метаданных:\nAthena сканирует 0 КБ", 620, 230, "y", 340, 100),
    N("bk", "datalake_bucket/ (таблица sales)", 300, 450, "p", 460, 70),
    N("y20", "year=2020/\nfile1.parquet", 0, 590, "g", 240, 80),
    N("y21", "year=2021/\nfile1.parquet", 280, 590, "q", 240, 80),
    N("y22", "year=2022/\nfile1.parquet", 560, 590, "q", 240, 80),
    N("y23", "year=2023/\nfile1.parquet", 840, 590, "q", 240, 80),
    N("w", "WHERE year = 2020:\nоткрывается одна папка из четырёх", 0, 750, "y", 420, 80),
    T("Файлы по 128 МБ - 1 ГБ: мелкие файлы замедляют запрос", 480, 780, 18, "#e03131"),
], edges=[E("csv", "pq", "конвертация"), E("pq", "q1"), E("pq", "q2"),
          E("bk", "y20"), E("bk", "y21"), E("bk", "y22"), E("bk", "y23"), E("y20", "w")])

# ---------- Glue Studio jobs: denormalization and enrichment ----------
D["ch07-denormalize-job"] = dict(items=[
    N("film", "film\n(фильмы)", 0, 100, "p", 260, 90),
    N("fc", "film_category\n(фильм - категория)", 0, 270, "p", 260, 90),
    N("j1", "Left join\nпо film_id", 400, 185, "g", 260, 90),
    N("cat", "category\n(названия категорий)", 800, 20, "p", 260, 90),
    N("j2", "Left join\nпо category_id", 800, 185, "g", 260, 90),
    N("den", "Change Schema:\nлишние столбцы убраны,\nname = category_name", 1200, 175, "y", 300, 110),
    N("str", "streams\n(просмотры из потока)", 800, 400, "p", 260, 90),
    N("j3", "Left join\nпо film_id", 1200, 390, "g", 260, 90),
    N("res", "streaming_films:\nпросмотр + фильм + категория", 1200, 560, "pu", 300, 100),
    T("Job 1: денормализация фильмов", 0, 0, 18, "#2f9e44"),
    T("Job 2: обогащение просмотров", 0, 440, 18, "#2f9e44"),
], edges=[E("film", "j1"), E("fc", "j1"), E("j1", "j2"), E("cat", "j2"), E("j2", "den"),
          E("str", "j3"), E("den", "j3"), E("j3", "res")])

# ---------- CDC: four ways to get the current state ----------
D["ch07-cdc-approaches"] = dict(items=[
    N("cdc", "CDC-файл из DMS в S3:\nстроки с I, U или D", 500, 0, "p", 340, 90),
    N("a1", "Append:\nдобавлять строки и время загрузки,\nхранить историю", 0, 200, "q", 320, 110),
    N("a2", "Upsert по расписанию:\nSpark сливает старое и новое,\nпишет новую версию", 360, 200, "y", 320, 110),
    N("a3", "Athena view:\nтаблица + CDC даёт\nпоследнее состояние", 720, 200, "y", 320, 110),
    N("a4", "Open table format:\nIceberg, Hudi, Delta Lake\nпринимают update и delete", 1080, 200, "g", 320, 110),
    N("res", "Потребители видят только\nтекущее состояние каждой записи", 500, 420, "pu", 340, 90),
    T("Традиционные подходы", 0, 100, 18, "#868e96"),
    T("Современный", 1130, 100, 18, "#2f9e44"),
], edges=[E("cdc", "a1"), E("cdc", "a2"), E("cdc", "a3"), E("cdc", "a4"),
          E("a1", "res", dashed=True), E("a2", "res"), E("a3", "res"), E("a4", "res")])

if __name__ == "__main__":
    run_all(D)
