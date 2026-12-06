#!/usr/bin/env python3
"""Chapter 9 (platform, metadata, observability) diagrams. Usage: ch09_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- main: how the nine essays fit together ----------
D["ch09-platform-map"] = dict(items=[
    N("build", "Строим:\nинфраструктура как код,\nплатформа как продукт", 0, 0, "p", 320, 100),
    N("doc", "Описываем:\nметаданные, data catalog,\nсловарь данных", 400, 0, "g", 320, 100),
    N("trace", "Прослеживаем:\nlineage", 800, 0, "y", 320, 100),
    N("watch", "Наблюдаем:\nдашборды, data observability", 1200, 0, "r", 320, 100),
    N("goal", "Данным можно доверять, а команда быстро находит и чинит проблемы", 200, 200, "pu", 1000, 80),
], edges=[E("build", "doc"), E("doc", "trace"), E("trace", "watch"),
          E("build", "goal"), E("doc", "goal"), E("trace", "goal"), E("watch", "goal")])

# ---------- essay 5: infrastructure as code flow ----------
D["ch09-iac-flow"] = dict(items=[
    N("code", "Модули кода\n(API gateway, Kinesis, IAM)", 0, 0, "p", 300, 90),
    N("git", "Система контроля\nверсий + pull request", 380, 0, "g", 300, 90),
    N("plan", "Показ изменений\nдо применения (plan)", 760, 0, "y", 300, 90),
    N("ci", "CI/CD:\nавтоматическое применение", 1140, 0, "pu", 300, 90),
    N("cloud", "Новый pipeline\nв облаке за минуты", 1140, 180, "g", 300, 90),
    N("console", "Ручной клик в консоли:\nбыстро один раз,\nошибки при повторе", 0, 180, "r", 300, 100),
], edges=[E("code", "git"), E("git", "plan"), E("plan", "ci"), E("ci", "cloud")])

# ---------- essay 48: metadata service as the hub ----------
D["ch09-metadata-service"] = dict(items=[
    N("s1", "Хранилище 1", 0, 0, "p", 240, 70),
    N("s2", "Хранилище 2", 0, 120, "p", 240, 70),
    N("s3", "Хранилище 3", 0, 240, "p", 240, 70),
    N("ms", "Metadata service:\nодин интерфейс\nнад всеми хранилищами", 400, 90, "pu", 320, 130),
    N("f1", "Поиск данных\nи партиций", 880, 0, "g", 280, 70),
    N("f2", "Контроль доступа\nи аудит", 880, 100, "g", 280, 70),
    N("f3", "Схемы: проверка\nи версии", 880, 200, "g", 280, 70),
    N("f4", "Высокая доступность,\nпростой интерфейс", 880, 300, "g", 280, 70),
], edges=[E("s1", "ms"), E("s2", "ms"), E("s3", "ms"),
          E("ms", "f1"), E("ms", "f2"), E("ms", "f3"), E("ms", "f4")])

# ---------- essay 74: operational lineage answers ----------
D["ch09-lineage-questions"] = dict(items=[
    N("in", "Входной набор:\nверсия, какая часть\nпрочитана", 0, 0, "p", 300, 100),
    N("job", "Преобразование:\nверсия кода, время,\nуспех или сбой", 400, 0, "y", 300, 100),
    N("out", "Выход: версия,\nсхема, число строк,\nраспределение", 800, 0, "p", 300, 100),
    N("q1", "Сбой: что изменилось выше?", 0, 220, "r", 340, 80),
    N("q2", "Задержка: где узкое место?", 380, 220, "r", 340, 80),
    N("q3", "Неверные данные: где дрейф?", 760, 220, "r", 340, 80),
    N("use", "Анализ влияния, приватность, поиск,\nсоответствие правилам, data governance", 150, 380, "g", 800, 90),
], edges=[E("in", "job"), E("job", "out"),
          E("job", "q2"), E("in", "q1"), E("out", "q3"),
          E("q1", "use"), E("q2", "use"), E("q3", "use")])

if __name__ == "__main__":
    run_all(D)
