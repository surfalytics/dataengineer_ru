#!/usr/bin/env python3
"""Глава 10 (Trino): диаграммы. Usage: python3 scripts/trino-diagrams/ch10_diagrams.py [name ...]"""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"

# ---------- Fig 10-1: что защищает Trino ----------
D["ch10-network-connections"] = dict(items=[
    N("cl", "Клиент\nCLI, JDBC, приложение", 0, 120, "p", 260, 100),
    Z("Trino cluster", 400, -40, 520, 420),
    N("co", "coordinator", 560, 20, "g", 220, 90),
    N("w1", "worker", 440, 210, "g", 180, 80),
    N("w2", "worker", 700, 300, "g", 180, 80),
    Z("Источники данных (по одному catalog)", 1040, -40, 340, 420),
    N("s1", "Объектное хранилище,\nHive Metastore", 1060, 20, "db", 300, 90),
    N("s2", "СУБД (PostgreSQL ...)", 1060, 250, "db", 300, 90),
    T("1. Клиент и coordinator: TLS и аутентификация", 0, 430, 18, GRAY),
    T("2. Внутри cluster: общий секрет и TLS", 0, 470, 18, GRAY),
    T("3. Cluster и источники: настройка каждого catalog", 0, 510, 18, GRAY),
    T("4. Права на данные: system и connector access control", 0, 550, 18, GRAY),
], edges=[E("cl", "co", "1"), E("co", "w1", "2"), E("co", "w2", "2"),
          E("w1", "s2", "3"), E("w2", "s1", "3")])

# ---------- Fig 10-2: LDAP ----------
D["ch10-ldap-auth"] = dict(items=[
    N("cl", "Клиент\nимя и пароль", 0, 60, "p", 240, 100),
    N("co", "coordinator\npassword authenticator", 400, 60, "g", 300, 100),
    N("ld", "LDAP-сервер\n(ldaps://)", 860, 60, "db", 260, 100),
    N("ok", "principal создан,\nзапрос выполняется", 400, 280, "y", 300, 90),
], edges=[E("cl", "co", "HTTPS"), E("co", "ld", "bind"), E("co", "ok", "bind успешен")])

# ---------- Fig 10-5 / 10-6: TLS, keystore и truststore ----------
D["ch10-tls-keystore"] = dict(items=[
    Z("coordinator", -20, -60, 380, 380),
    N("ks", "keystore\nприватный ключ +\nподписанный сертификат", 0, 20, "g", 340, 130),
    N("srv", "HTTPS-сервер\nport 8443", 0, 240, "g", 340, 60),
    Z("Клиент", 560, -60, 380, 380),
    N("ts", "truststore\nсертификаты, которым\nклиент доверяет", 580, 20, "y", 340, 130),
    N("cli", "CLI, JDBC,\nWeb UI", 580, 240, "p", 340, 60),
], edges=[E("srv", "cli", "сертификат"), E("ts", "cli", "проверка", head=False)])

# ---------- Fig 10-8: цепочка CA ----------
D["ch10-ca-chain"] = dict(items=[
    N("root", "Корневой сертификат CA\n(самоподписанный)", 0, 0, "r", 340, 100),
    N("mid", "Промежуточный сертификат CA", 0, 190, "q", 340, 90),
    N("trino", "Сертификат coordinator", 0, 370, "g", 340, 90),
    Z("truststore клиента", 520, -40, 380, 330),
    N("t1", "корневой сертификат", 540, 20, "y", 340, 80),
    N("t2", "промежуточный сертификат", 540, 190, "y", 340, 80),
    T("Клиент проверяет сертификат coordinator по цепочке, а не по каждому сертификату отдельно.", 0, 520, 18, GRAY),
], edges=[E("root", "mid", "подписывает"), E("mid", "trino", "подписывает"),
          E("t1", "root", "доверие", head=False)])

if __name__ == "__main__":
    run_all(D)
