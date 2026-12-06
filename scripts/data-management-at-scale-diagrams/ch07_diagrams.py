#!/usr/bin/env python3
"""Chapter 7 (Connecting the Dots) diagrams. Usage: ch07_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- main: tactical blueprint, figures 7-2, 7-3, 7-4 ----------
D["ch07-patterns-map"] = dict(items=[
    Z("Распространение данных (data distribution): работа с копией, eventually consistent", -20, -60, 1460, 300),
    N("d2", "2. Batch\nДешевле и проще.\nЕсть сверка или аудит,\nхватает данных на конец дня", 520, 20, "g", 400, 150),
    N("d1", "1. API-based\nЗагрузку или чтение хочет\nзапустить provider\nили consumer", 0, 20, "g", 400, 150),
    N("d3", "3. Event-based\nСостояние передаётся\nреактивно, например CDC.\nЗадержка минуты или секунды", 1040, 20, "g", 400, 150),
    Z("Интеграция приложений (application integration): скорость и сильная согласованность", -20, 300, 1460, 300),
    N("a6", "6. API через API gateway\nСильно согласованное чтение,\nсинхронный вызов команды,\nданные из системы-источника", 0, 380, "p", 400, 150),
    N("a4", "4. Event broker\nАсинхронно: устойчиво,\nмасштабируется, переживает\nсбои сети", 520, 380, "y", 400, 150),
    N("a5", "5. Message queue\nАсинхронно: очередь как буфер,\nretry, dead letter queue", 1040, 380, "y", 400, 150),
    N("mix", "Комбинации: CQRS (запросы в data product, команды в систему), события для SCD,\nочередь перед API gateway (queue-based load leveling)", 0, 680, "pu", 1440, 100),
], edges=[])

# ---------- figure 7-5: three models on provider and consumer sides ----------
D["ch07-model-linkage"] = dict(items=[
    T("Сторона data provider", 0, -50, 22, "#1e1e1e"),
    T("Связка в каталоге", 450, -50, 22, "#1e1e1e"),
    T("Сторона consumer", 900, -50, 22, "#1e1e1e"),
    N("cp", "Концептуальная модель\nдомена-источника\n(бизнес-термины)", 0, 0, "p", 320, 110),
    N("lp", "Логическая модель:\nприложение, интерфейсы,\ndata product", 0, 180, "p", 320, 110),
    N("pp", "Физическая модель:\nтаблицы, схемы API,\nформаты файлов", 0, 360, "p", 320, 110),
    N("k1", "Business glossary,\nknowledge graph", 450, 0, "g", 320, 110),
    N("k2", "Связи сущностей\nс бизнес-терминами", 450, 180, "g", 320, 110),
    N("k3", "Технические метаданные:\nимена, колонки, схемы", 450, 360, "g", 320, 110),
    N("cc", "Концептуальная модель\nconsumer\n(контекст обогащён)", 900, 0, "y", 320, 110),
    N("lc", "Логическая модель\nцелевого приложения", 900, 180, "y", 320, 110),
    N("pc", "Физическая модель\n(без интерфейсных моделей)", 900, 360, "y", 320, 110),
], edges=[E("cp", "lp"), E("lp", "pp"), E("cc", "lc"), E("lc", "pc"),
          E("cp", "k1"), E("lp", "k2"), E("pp", "k3"),
          E("cc", "k1"), E("lc", "k2"), E("pc", "k3")])

# ---------- figure 7-6: domain boundaries ----------
D["ch07-domain-boundaries"] = dict(items=[
    Z("Домен A (source-aligned)", -20, -60, 540, 220),
    N("appA", "Операционное\nприложение A", 0, 10, "p", 220, 90),
    N("dpA", "Data product A", 280, 10, "g", 220, 90),
    Z("Домен B (source-aligned)", 600, -60, 540, 220),
    N("appB", "Операционное\nприложение B", 620, 10, "p", 220, 90),
    N("dpB", "Data product B", 900, 10, "g", 220, 90),
    N("store", "Централизованно управляемые storage services:\nздесь доступны data products", 320, 250, "pu", 740, 90),
    Z("Домен C (consumer-aligned)", -20, 450, 540, 220),
    N("dpC", "Слой домена C:\nтрансформация под себя,\nсвой data product", 0, 500, "y", 480, 120),
    Z("Домен D (consumer-aligned)", 600, 450, 540, 220),
    N("dpD", "Виртуализированный\nдоступ: данные\nбез копии", 890, 500, "y", 230, 120),
    N("no", "Запрещено: читать внутреннее\nустройство приложения или\nсырые входные данные чужого домена", 1260, 10, "r", 340, 110),
], edges=[E("dpA", "store"), E("dpB", "store"), E("store", "dpC"), E("store", "dpD")])

# ---------- figures 7-7 and 7-8: operating model + Team Topologies ----------
D["ch07-operating-model"] = dict(items=[
    N("dom", "Доменные команды\n(stream-aligned team)\nбизнес-ценность, data products", 0, 0, "y", 520, 110),
    N("plat", "Команда платформы данных\n(platform team)\nбезопасность, отчётность, governance,\nинтеграция и распространение, аналитика", 0, 220, "g", 520, 140),
    N("inf", "Команда инфраструктуры (cloud)\nстоимость, аудит, контроль,\nполитики compliant by design", 0, 480, "p", 520, 130),
    N("en", "Enabling team\nэксперты, которые обучают\nи связывают команды", 700, 0, "pu", 440, 110),
    N("cs", "Complicated subsystem team\nсложные подсистемы: например,\nonboarding данных с ML", 700, 230, "pu", 440, 120),
    T("Команды данных и инфраструктуры вместе дают platform team для доменов", 0, 700, 18, "#868e96"),
], edges=[E("dom", "plat"), E("plat", "inf"), E("en", "dom"), E("cs", "plat")])

if __name__ == "__main__":
    run_all(D)
