#!/usr/bin/env python3
"""Chapter 6 (Defining data contracts) diagrams. Usage: ch06_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- Fig 6.1, 6.12, 6.13: как схема попадает в сообщение ----------
D["ch06-registry-flow"] = dict(items=[
    T("Schema Registry: схема лежит в реестре, в сообщении только её номер", 0, -60, 24, "#1971c2"),
    N("prod", "ProfileService\nproducer + serializer", 0, 0, "p", 300, 110),
    N("reg", "Schema Registry\nREST API, кластер\nsubject и версии схем", 540, 0, "pu", 320, 110),
    N("cons", "Customer360Service\nconsumer + deserializer", 1120, 0, "p", 320, 110),
    N("schemas", "topic _schemas\n(compacted)\nхранилище схем", 540, 230, "n", 320, 110),
    N("msg", "Сообщение в topic:\nmagic byte (1 байт) | schema ID (4 байта) | данные", 0, 460, "y", 520, 110),
    N("kafka", "Kafka cluster\nbroker не читает данные,\nхранит байты", 1120, 460, "g", 320, 110),
    N("cache", "Клиент кэширует схему:\nверсии неизменяемы", 1590, 0, "n", 320, 110),
], edges=[E("prod", "reg", "1. схема, ID"), E("reg", "schemas", "хранит"),
          E("prod", "msg", "2. serialize"), E("msg", "kafka", "3. produce"),
          E("kafka", "cons", "4. consume"), E("cons", "reg", "5. схема по ID"),
          E("cons", "cache", "6. кэш", dashed=True)])

# ---------- Fig 6.2-6.4: fact event и delta event ----------
D["ch06-fact-delta"] = dict(items=[
    T("Пользователь сменил телефон: два способа описать событие", 0, -60, 24, "#1971c2"),
    N("chg", "ProfileService\nтелефон изменился", 0, 140, "p", 300, 110),
    N("fact", "Fact event (state event)\nUserProfileUpdated:\nвсе поля профиля,\nвключая адреса и соцсети", 480, 0, "g", 380, 140),
    N("delta", "Delta event\nUserPhoneNumberUpdated:\nuserId и новый телефон", 480, 280, "y", 380, 140),
    N("fplus", "Плюсы: просто для нового consumer,\nтекущее состояние = последнее событие.\nМинусы: больше трафика,\nвсе видят все поля.", 1040, 0, "n", 420, 140),
    N("dplus", "Плюсы: мало данных,\nвидны только нужные поля.\nМинусы: состояние надо собирать\nиз всех событий подряд.", 1040, 280, "n", 420, 140),
], edges=[E("chg", "fact"), E("chg", "delta"), E("fact", "fplus", dashed=True), E("delta", "dplus", dashed=True)])

# ---------- Fig 6.8, 6.9, 6.14, 6.15: кого обновляют первым ----------
D["ch06-compat-order"] = dict(items=[
    T("Режимы совместимости: кого обновляют первым", 0, -60, 24, "#1971c2"),
    Z("BACKWARD (режим по умолчанию)", -40, 0, 1500, 270),
    N("b1", "1. Consumer V2\nобновлён первым", 0, 70, "g", 300, 110),
    N("b2", "Читает старые (V1)\nи новые (V2) сообщения", 460, 70, "p", 360, 110),
    N("b3", "2. Producer обновляется\nпотом, когда готов", 980, 70, "y", 340, 110),
    Z("FORWARD", -40, 330, 1500, 270),
    N("f1", "1. Producer V2\nобновлён первым", 0, 400, "g", 300, 110),
    N("f2", "Старый consumer V1\nчитает новые сообщения\nи игнорирует лишнее", 460, 400, "p", 360, 110),
    N("f3", "2. Consumer обновляется\nпотом, когда готов", 980, 400, "y", 340, 110),
    N("full", "FULL = BACKWARD + FORWARD: порядок обновления любой.\nTRANSITIVE: проверка против всех прошлых версий.", 0, 660, "n", 1320, 90),
], edges=[E("b1", "b2"), E("b2", "b3"), E("f1", "f2"), E("f2", "f3")])

# ---------- Fig 6.17 и порядок миграции при breaking change ----------
D["ch06-migration"] = dict(items=[
    T("Несовместимое изменение схемы в compacted topic: миграция в новый topic", 0, -60, 24, "#1971c2"),
    N("p1", "Фаза 0\nProducer V1", 0, 60, "p", 260, 90),
    N("o1", "topic Orders V1", 400, 60, "y", 260, 90),
    N("c1", "Consumer V1", 800, 60, "p", 260, 90),
    N("mig", "Фаза 1\nMigrationService\nключи и timestamp\nсохраняются", 400, 280, "pu", 300, 130),
    N("o2", "topic Orders V2", 900, 280, "g", 260, 90),
    N("p2", "Фаза 2\nProducer V2", 400, 520, "p", 260, 90),
    N("c2", "Consumer V2", 900, 520, "p", 260, 90),
], edges=[E("p1", "o1"), E("o1", "c1"), E("o1", "mig", "читает"), E("mig", "o2", "пишет"),
          E("p2", "o2", "после миграции"), E("o2", "c2")])

if __name__ == "__main__":
    run_all(D)
