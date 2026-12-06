#!/usr/bin/env python3
"""Chapter 8 (data governance and security) diagrams. Usage: ch08_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- Figure 8-1: governance framework, domains + central team ----------
D["ch08-governance-framework"] = dict(items=[
    Z("Домены: кросс-функциональные команды", -20, -60, 1110, 230),
    N("owner", "Владелец данных:\nкачество, определения,\nклассификации", 0, 0, "p", 200, 100),
    N("app", "Владелец приложения:\nинтерфейсы, доступ,\nпоставка", 220, 0, "p", 200, 100),
    N("creator", "Создатель данных:\nсоздаёт данные по\nсогласию владельцев", 440, 0, "p", 200, 100),
    N("steward", "Data steward:\nследит за политиками\nи стандартами", 660, 0, "p", 200, 100),
    N("user", "Бизнес-пользователь\nи пользователь данных:\nтребования", 880, 0, "p", 200, 100),
    N("cdo", "Chief data officer:\nстратегия, видение,\nстандарты", 0, 300, "y", 340, 100),
    N("body", "Команда governance:\nконтроль, обучение,\nаудит, RACI", 370, 300, "g", 340, 100),
    N("arch", "Архитекторы и инженеры платформы:\nинтероперабельность, метаданные,\nбезопасность", 740, 300, "pu", 340, 100),
    T("Центр задаёт рамку и платформу, домены выполняют работу", 250, 210, 18, "#868e96"),
], edges=[E("body", "creator", "рамка, обучение"),
          E("cdo", "body"), E("arch", "body", dashed=True)])

# ---------- Figure 8-5: ABAC with PEP, PDP, PIP, PAP ----------
D["ch08-abac"] = dict(items=[
    N("req", "Запрос данных\n(query) от пользователя", 0, 0, "n", 300, 90),
    N("pep", "PEP\nперехватывает запрос\nи защищает данные", 0, 190, "y", 300, 100),
    N("data", "Данные\n(data product)", 0, 400, "db", 300, 90),
    N("pap", "PAP\nхранилище политик\nбезопасности", 480, 0, "g", 300, 100),
    N("pdp", "PDP\nсверяет запрос\nс политиками", 480, 190, "r", 300, 100),
    N("pip", "PIP\nатрибуты пользователя,\nданных и среды", 960, 190, "q", 300, 100),
    T("Пример: тег Employee Information + не сотрудник HR = отказ", 480, 420, 18, "#e03131"),
], edges=[E("req", "pep"), E("pep", "pdp", "проверка"),
          E("pap", "pdp", "политики"), E("pip", "pdp", "атрибуты"),
          E("pep", "data", "доступ, если решение «да»", dashed=True)])

# ---------- Figures 8-6, 8-7: security components of the data product architecture ----------
D["ch08-security-architecture"] = dict(items=[
    N("ing", "Metadata-driven ingestion\nframework (PIP):\nкакие data product готовы", 0, 0, "p", 300, 100),
    N("obs", "Observability store (PIP):\nздоровье и состояние\ndata product", 400, 0, "p", 300, 100),
    N("cat", "Data catalog (PIP):\nтермины, метки,\nклассификации, lineage", 800, 0, "p", 300, 100),
    N("dca", "Data contract application\n(PDP + PAP):\nконтракты и политики", 400, 220, "r", 300, 110),
    N("cons", "Consumer\n(запрос данных)", -50, 440, "n", 300, 90),
    N("side", "Data product sidecar (PEP):\nмаски, фильтры строк\nи колонок", 450, 430, "y", 300, 110),
    N("dp", "Data product\n(хранилища домена)", 1000, 440, "db", 300, 90),
], edges=[E("ing", "dca"), E("obs", "dca"), E("cat", "dca"),
          E("dca", "side", "решение и политики"),
          E("cons", "side", "запрос"), E("side", "dp", "данные")])

# ---------- Figure 8-9: API authorization flow ----------
D["ch08-api-security"] = dict(items=[
    N("cons", "API consumer", 0, 0, "n", 300, 90),
    N("gw", "API gateway (PEP):\nпроверяет токен\nи scope", 580, 0, "y", 300, 100),
    N("prov", "API provider:\nрешает, какие данные\nвернуть", 1260, 0, "p", 300, 100),
    N("auth", "Authorization server:\nвыдаёт identity\nили access token", 0, 220, "g", 300, 100),
    N("dca", "Data contract application:\nисточник политик\nAPI и PDP", 580, 220, "r", 300, 100),
], edges=[E("cons", "auth", "1. вход, токен"),
          E("cons", "gw", "2. запрос с токеном"),
          E("gw", "prov", "3. запрос + контекст"),
          E("dca", "gw", "политики", dashed=True),
          E("prov", "dca", "может спросить как PDP", dashed=True)])

if __name__ == "__main__":
    run_all(D)
