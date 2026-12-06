#!/usr/bin/env python3
"""Chapter 9 (Managing Kafka within the enterprise) diagrams. Usage: ch09_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- Fig 9.1 + 9.5: control plane и data plane ----------
D["ch09-planes"] = dict(items=[
    Z("Control plane: кворум контроллеров хранит метаданные", -40, -40, 1160, 190),
    N("f1", "Controller\nfollower", 0, 20, "pu", 280, 90),
    N("lead", "Controller\nleader (active controller)", 440, 20, "pu", 300, 90),
    N("f2", "Controller\nfollower", 880, 20, "pu", 240, 90),
    Z("Data plane: brokers хранят и отдают сообщения", -40, 330, 1160, 190),
    N("b1", "Broker 1", 0, 390, "g", 240, 90),
    N("b2", "Broker 2", 440, 390, "g", 240, 90),
    N("b3", "Broker 3", 840, 390, "g", 240, 90),
    N("adm", "Admin client\nсоздаёт topic", 0, 640, "y", 240, 90),
    N("app", "Producers\nи consumers", 840, 640, "y", 240, 90),
], edges=[E("f1", "lead", "fetch", head=True), E("f2", "lead", "fetch"),
          E("b1", "lead", "heartbeat, fetch"), E("b2", "lead", "heartbeat, fetch"),
          E("b3", "lead", "heartbeat, fetch"),
          E("adm", "b1", "запрос"), E("app", "b3", "сообщения")])

# ---------- Fig 9.2: как проходит обновление метаданных ----------
D["ch09-metadata-update"] = dict(items=[
    T("Создание topic: путь обновления метаданных", 0, -60, 24, "#1971c2"),
    N("cl", "1. Admin client\nCreateTopics", 0, 0, "y", 280, 100),
    N("br", "2. Broker\nпересылает запрос\nleader контроллеру", 400, 0, "g", 280, 110),
    N("ld", "3. Leader контроллер\nдобавляет запись\nв metadata log", 800, 0, "pu", 300, 110),
    N("fo", "4. Followers забирают\nзапись (fetch)\nи пишут в свой лог", 800, 230, "pu", 300, 110),
    N("cm", "5. Большинство\nподтвердило:\nзапись committed", 800, 460, "g", 300, 110),
    N("bf", "6. Brokers забирают\nновые метаданные\nи обновляют кэш", 400, 460, "g", 280, 110),
    N("ok", "7. Клиенты видят\nновый topic\nи его партиции", 0, 460, "y", 280, 110),
], edges=[E("cl", "br"), E("br", "ld"), E("ld", "fo", "реплика"),
          E("fo", "cm", "offset в fetch = ack"), E("cm", "bf", "fetch"), E("bf", "ok")])

# ---------- Fig 9.7-9.9: три схемы гибридного Kafka ----------
D["ch09-hybrid"] = dict(items=[
    Z("A. Два кластера и replication tool", -40, -40, 1500, 200),
    N("a_loc", "Локальный\nKafka-кластер", 0, 20, "g", 260, 90),
    N("a_cl", "Kafka-кластер\nв облаке", 760, 20, "g", 260, 90),
    N("a_an", "Аналитические\nсервисы", 1160, 20, "p", 260, 90),
    Z("Б. Один локальный кластер и Kafka Connect", -40, 230, 1500, 200),
    N("b_loc", "Локальный\nKafka-кластер", 0, 290, "g", 260, 90),
    N("b_con", "Kafka Connect\n(sink connectors)", 380, 290, "y", 260, 90),
    N("b_an", "Аналитические\nсервисы", 1160, 290, "p", 260, 90),
    Z("В. Kafka только в облаке", -40, 500, 1500, 280),
    N("c_app", "Локальные\nклиенты", 0, 540, "y", 260, 90),
    N("c_con", "Kafka Connect\nна своей стороне", 0, 670, "y", 260, 90),
    N("c_cl", "Kafka-кластер\nв облаке", 760, 600, "g", 260, 90),
    N("c_an", "Аналитические\nсервисы", 1160, 600, "p", 260, 90),
], edges=[E("a_loc", "a_cl", "MirrorMaker / Replicator"), E("a_cl", "a_an"),
          E("b_loc", "b_con"), E("b_con", "b_an", "в облако"),
          E("c_app", "c_cl", "produce напрямую"), E("c_con", "c_cl", "push"), E("c_cl", "c_an")])

# ---------- Fig 9.12 + 9.13: шифрование данных в состоянии покоя ----------
D["ch09-e2ee"] = dict(items=[
    T("A. Шифрование в клиентах", 0, -80, 22, "#1971c2"),
    N("kms", "KMS\nвыдаёт ключи", 440, 0, "y", 260, 90),
    N("p1", "Producer\nшифрует", 0, 230, "p", 260, 100),
    N("k1", "Broker\nхранит шифротекст", 440, 230, "g", 260, 100),
    N("c1", "Consumer\nрасшифровывает", 880, 230, "p", 260, 100),
    T("Б. Шифрование в прокси: клиенты не меняются", 0, 450, 22, "#1971c2"),
    N("p2", "Producer", 0, 540, "p", 260, 90),
    N("c2", "Consumer", 0, 700, "p", 260, 90),
    N("px", "Прокси шифрует\nи расшифровывает,\nключи берёт из KMS", 500, 590, "y", 300, 120),
    N("k2", "Broker\nхранит шифротекст", 1000, 590, "g", 260, 120),
], edges=[E("kms", "p1", "ключ", dashed=True), E("kms", "c1", "ключ", dashed=True),
          E("p1", "k1", "шифротекст"), E("k1", "c1", "шифротекст"),
          E("p2", "px", "открытый текст"), E("px", "k2", "шифротекст"),
          E("px", "c2", "открытый текст")])

if __name__ == "__main__":
    run_all(D)
