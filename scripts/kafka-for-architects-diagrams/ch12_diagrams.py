#!/usr/bin/env python3
"""Chapter 12 (What's next for Kafka) diagrams. Usage: ch12_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- Fig 12.1: low-code платформа создаёт артефакты в Kafka ----------
D["ch12-low-code-deploy"] = dict(items=[
    T("Low-code платформа: сценарий превращается в готовые артефакты", 0, -60, 24, "#1971c2"),
    N("user", "Автор сценария\n(визуально или в YAML)", 0, 160, "p", 280, 110),
    N("scen", "1. Сценарий:\nописание логики\nиз готовых блоков", 400, 160, "pu", 280, 110),
    N("engine", "2. Движок платформы\nпакует приложение\nи запускает контейнер", 830, 160, "y", 300, 110),
    N("topics", "3. Kafka topics", 1260, 0, "g", 260, 90),
    N("schemas", "4. Схемы\nв Schema Registry", 1260, 160, "g", 260, 90),
    N("flink", "4. Задачи\nApache Flink", 1260, 320, "g", 260, 90),
], edges=[E("user", "scen"), E("scen", "engine", "deploy"),
          E("engine", "topics"), E("engine", "schemas"), E("engine", "flink")])

# ---------- Fig 12.3 + 12.4: serverless и edge ----------
D["ch12-runtimes"] = dict(items=[
    Z("Serverless: функция публикует события в Kafka", -40, -60, 1640, 230),
    N("br", "Браузер", 0, 0, "p", 220, 90),
    N("gw", "AWS API Gateway", 340, 0, "p", 240, 90),
    N("fn", "AWS Lambda\nконвертирует данные", 700, 0, "y", 260, 90),
    N("k1", "Kafka\ntopic", 1110, 0, "g", 220, 90),
    Z("Edge: маленький кластер рядом с источником", -40, 230, 1640, 230),
    N("iot", "IoT-датчики\nна месте", 0, 290, "p", 220, 90),
    N("small", "Маленький Kafka-кластер\nлокальная обработка", 340, 290, "y", 280, 90),
    N("link", "MirrorMaker или\nCluster Linking", 760, 290, "pu", 260, 90),
    N("full", "Полный Kafka-кластер\nв дата-центре", 1200, 290, "g", 300, 90),
], edges=[E("br", "gw", "HTTP"), E("gw", "fn"), E("fn", "k1", "produce"),
          E("iot", "small"), E("small", "link"), E("link", "full", "репликация")])

# ---------- Fig 12.5: путь producer в diskless Kafka ----------
D["ch12-diskless-produce"] = dict(items=[
    T("Diskless Kafka: путь записи (KIP-1150)", 0, -60, 24, "#1971c2"),
    N("prod", "Producer", 0, 0, "p", 240, 90),
    N("brk", "Broker\nбез локального лога", 420, 0, "y", 280, 90),
    N("obj", "Объектное хранилище\n(S3, GCS)", 980, 0, "g", 300, 90),
    N("coord", "Batch coordinator\nхранит метаданные,\nвыдаёт offset", 420, 250, "pu", 300, 110),
    N("resp", "Ответ producer:\nзапись принята", 0, 250, "p", 240, 90),
], edges=[E("prod", "brk", "1. produce"), E("brk", "obj", "2. загрузка файла"),
          E("brk", "coord", "3. метаданные батча"), E("coord", "resp", "4. offset", dashed=True)])

# ---------- Fig 12.6 + 12.7: ML на потоке ----------
D["ch12-ml-streaming"] = dict(items=[
    T("Модель на потоке: готовая модель и инкрементальное обучение", 0, -60, 24, "#1971c2"),
    N("train", "Обучение в batch\nна истории,\nпроверка модели", 0, 0, "n", 280, 110),
    N("model", "Модель\npredict()", 450, 0, "y", 240, 110),
    N("inp", "Topic с событиями", 0, 260, "g", 280, 90),
    N("app", "Приложение\nKafka Streams", 450, 260, "pu", 260, 90),
    N("out", "Topic с предсказаниями", 1220, 260, "g", 300, 90),
    N("acc", "Накопить\nмини-батч", 450, 480, "p", 240, 90),
    N("upd", "Обновить\nпараметры модели", 880, 480, "r", 280, 90),
], edges=[E("train", "model", "deploy"), E("model", "app", "predict"),
          E("inp", "app", "consumer"), E("app", "out", "producer"),
          E("app", "acc", "онлайн-обучение", dashed=True), E("acc", "upd"),
          E("upd", "model", "новая версия", dashed=True)])

if __name__ == "__main__":
    run_all(D)
