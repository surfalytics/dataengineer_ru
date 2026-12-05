#!/usr/bin/env python3
"""Data Engineering for Multimodal AI, chapter 7 (streaming and adaptive pipelines) diagrams.
Usage: python3 scripts/multimodal-ai-diagrams/ch07_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 7-1: lambda vs kappa.
D["ch07-lambda-kappa"] = dict(items=[
    Z("Lambda: два пути и две версии правды", -30, -70, 1380, 330),
    N("l_src", "Источник\nданных", 0, 40, "p", 220, 100),
    N("l_batch", "Batch layer\nполный пересчёт, задержка", 400, -10, "y", 340, 90),
    N("l_speed", "Speed layer\nбыстрый, но приблизительный", 400, 140, "y", 340, 90),
    N("l_serve", "Serving: склеиваем\nдва ответа, две кодовые базы", 920, 40, "r", 360, 100),
    Z("Kappa: один append-only log, история через replay", -30, 340, 1380, 330),
    N("k_src", "Источник\nданных", 0, 440, "p", 220, 100),
    N("k_log", "Единый append-only log\n(одна правда)", 360, 440, "g", 300, 100),
    N("k_proc", "Processors читают log\nв реальном времени", 790, 440, "g", 300, 100),
    N("k_out", "Результат", 1170, 440, "g", 160, 100),
    T("Нужна история заново: прочитайте log с начала (replay). Кодовая база одна.", 0, 600, 18, "#868e96"),
], edges=[E("l_src", "l_batch"), E("l_src", "l_speed"), E("l_batch", "l_serve"), E("l_speed", "l_serve"),
          E("k_src", "k_log"), E("k_log", "k_proc"), E("k_proc", "k_out")])

# Fig 7-2, 7-3, 7-7: the FieldSense streaming pipeline (main diagram).
D["ch07-fieldsense-pipeline"] = dict(items=[
    T("Каждое сообщение несёт три заголовка: event_ts, field_id, modal_tag (плюс CRC)", 0, -60, 18, "#1971c2"),
    N("drone", "Камера дрона\nJPEG, 2 Hz", 0, 0, "p", 230, 90),
    N("soil", "Датчик почвы\nVWC и pH, 1 Hz", 0, 160, "p", 230, 90),
    N("wx", "Погодный API\nJSON", 0, 320, "p", 230, 90),
    N("pre1", "Декодирование кадра,\nvector 1 x 256, ~25 мс", 330, 0, "y", 270, 90),
    N("pre2", "VWC в [0, 1],\nmedian из 5 замеров", 330, 160, "y", 270, 90),
    N("pre3", "Единицы и формат\nпроверены", 330, 320, "y", 270, 90),
    N("join", "Windowed fusion\nevent-time join по field_id\nокно 1 с, шаг 200 мс", 700, 130, "g", 290, 150),
    N("route", "Inference router\nper-event, batch,\nedge, cloud fallback", 1090, 130, "pu", 280, 150),
    N("act", "Actuation: клапан\nили опрыскиватель", 1470, 0, "g", 280, 90),
    N("wh", "Хранилище: признаки\nи ответы модели", 1470, 160, "g", 280, 90),
    N("arch", "Архив сырых данных\n(object storage)", 1470, 320, "g", 280, 90),
    N("quar", "Quarantine: опоздали\nпосле watermark или\nне прошли схему", 700, 480, "r", 290, 110),
], edges=[E("drone", "pre1"), E("soil", "pre2"), E("wx", "pre3"),
          E("pre1", "join"), E("pre2", "join"), E("pre3", "join"),
          E("join", "route"), E("route", "act"), E("route", "wh"), E("route", "arch"),
          E("join", "quar", "опоздали", dashed=True)])

# Fig 7-6, 7-30, 7-31: inference routing decision tree.
D["ch07-router-tree"] = dict(items=[
    N("rec", "Fused-запись\nвходит в router", 500, 0, "p", 260, 90),
    N("q1", "Нет soil\nв записи?", 480, 130, "q", 300, 140, shape="diamond"),
    N("fb", "Vision-only\nfallback-модель", 50, 160, "y", 260, 90),
    N("q2", "Очередь\nдлинная?", 480, 380, "q", 300, 140, shape="diamond"),
    N("bat", "Batched: 8 записей за проход,\n~50 мс на запись + буфер", 880, 405, "y", 340, 90),
    N("per", "Per-event gRPC\n~100 мс", 510, 620, "y", 240, 90),
    N("q3", "Entropy > 0.45\n(confidence < 0.55)?", 470, 800, "q", 320, 150, shape="diamond"),
    N("cloud", "Эскалация: большая\nоблачная модель", 880, 850, "pu", 300, 90),
    N("acc", "Принять результат\nedge-модели", 70, 850, "g", 280, 90),
    T("Каждый выбор (путь, время, entropy) пишется в лог для мониторинга", 400, 1010, 18, "#868e96"),
], edges=[E("rec", "q1"), E("q1", "fb", "да"), E("q1", "q2", "нет"),
          E("q2", "bat", "да"), E("q2", "per", "нет"),
          E("fb", "q3"), E("bat", "q3"), E("per", "q3"),
          E("q3", "cloud", "да"), E("q3", "acc", "нет")])

# Fig 7-28, 7-29: fusion window +-500 ms.
D["ch07-fusion-window"] = dict(items=[
    T("Окно fusion: плюс-минус 500 мс, ключ plot_id", 330, -60, 20, "#1971c2"),
    N("t1", "Кадр t1\n46.100 с", 120, 0, "p", 200, 80),
    N("t2", "Кадр t2\n46.600 с", 520, 0, "p", 200, 80),
    N("t3", "Кадр t3\n47.100 с", 920, 0, "p", 200, 80),
    N("s1", "Замер почвы s1\n46.000 с", 0, 260, "y", 240, 80),
    N("s2", "Замер почвы s2\n47.000 с", 880, 260, "y", 240, 80),
    N("fb", "Vision-only fallback\nнет пары в окне", 490, 460, "r", 260, 90),
    T("Кадры идут 2 раза в секунду, замеры 1 раз: пара есть не у каждого кадра, так задумано.", 0, 600, 18, "#868e96"),
], edges=[E("t1", "s1", "100 мс: fused"), E("t3", "s2", "100 мс: fused"),
          E("t2", "fb", "600 мс: вне окна")])

# Fig 7-15, 7-16, 7-17: four monitoring layers around the pipeline DAG.
D["ch07-layered-monitoring"] = dict(items=[
    N("ing", "Ingestion", 0, 300, "p", 220, 90),
    N("pre", "Preprocessing\nпо modality", 320, 300, "p", 220, 90),
    N("fus", "Fusion\nwindow join", 640, 300, "p", 220, 90),
    N("inf", "Inference\nrouter", 960, 300, "p", 220, 90),
    N("out", "Fan-out", 1280, 300, "p", 220, 90),
    N("m1", "Слой 1: input drift\nпропуски, диапазон,\nединицы, версия схемы", 280, 40, "y", 300, 110),
    N("m2", "Слой 2: latency drift\nalign_gap, доля\nпропавших modality", 600, 40, "y", 300, 110),
    N("m3", "Слой 3: cross-modal drift\nPearson, cosine, MMD\nпо fused-записям", 600, 560, "y", 300, 110),
    N("m4", "Слой 4: inference и feedback\nentropy, путь router,\noverride rate", 960, 560, "y", 300, 110),
], edges=[E("ing", "pre"), E("pre", "fus"), E("fus", "inf"), E("inf", "out"),
          E("m1", "pre", dashed=True), E("m2", "fus", dashed=True),
          E("m3", "fus", dashed=True), E("m4", "inf", dashed=True)])

# Fig 7-18, 7-19: safe retraining. Skipped: same loop as ch08-retraining (chapter 8).

# Fig 7-20, 7-21, 7-22: edge-cloud partition.
D["ch07-edge-cloud"] = dict(items=[
    Z("Edge: должно работать без сети", -30, -70, 1330, 240),
    N("e1", "Preprocessing\nпо modality", 0, 0, "y", 270, 90),
    N("e2", "Лёгкий inference\n30 FPS", 330, 0, "y", 270, 90),
    N("e3", "Локальный буфер\nполноразмерных кадров", 660, 0, "y", 270, 90),
    N("e4", "Сжатие payload\nvector вместо кадра", 990, 0, "y", 270, 90),
    N("bus", "Message bus: граница синхронизации, event_ts с GPS-временем", 0, 270, "q", 1260, 80),
    Z("Cloud: нужна полная картина и тяжёлый расчёт", -30, 440, 1330, 240),
    N("c1", "Fusion и join\nмежду потоками", 0, 500, "g", 270, 90),
    N("c2", "Ensemble inference\nи router", 330, 500, "g", 270, 90),
    N("c3", "Сезонная аналитика\nи feedback loops", 660, 500, "g", 270, 90),
    N("c4", "Retraining, CI/CD\nи OTA-выкладка", 990, 500, "g", 270, 90),
    T("Правило: всё выше шины переживает обрыв связи, всё ниже получает полную картину.", 0, 720, 18, "#868e96"),
], edges=[E("e1", "bus"), E("e2", "bus"), E("e3", "bus"), E("e4", "bus"),
          E("bus", "c1"), E("bus", "c2"), E("bus", "c3"), E("bus", "c4")])

# Fig 7-24, 7-25, 7-26: federated learning loop.
D["ch07-federated"] = dict(items=[
    N("d1", "Jetson, ферма 1\nлокальное обучение\nна ring buffer", 0, 0, "p", 300, 110),
    N("d2", "Jetson, ферма 2\nлокальное обучение\nна ring buffer", 440, 0, "p", 300, 110),
    N("d3", "Jetson, ферма 3\nлокальное обучение\nна ring buffer", 880, 0, "p", 300, 110),
    N("agg", "Federated aggregator\nпроверка подписи, FedAvg или FedProx\nвес: записи, свежесть, полнота modality", 150, 260, "y", 880, 110),
    N("gate", "Shadow-оценка кандидата против baseline", 150, 490, "q", 880, 90),
    N("ota", "Лучше baseline:\nOTA на весь парк", 150, 690, "g", 400, 90),
    N("roll", "Хуже baseline: rollback,\nпричина и версия в лог", 630, 690, "r", 400, 90),
    T("Сырые данные не покидают устройство: уходят только подписанные обновления модели.", 100, 830, 18, "#868e96"),
], edges=[E("d1", "agg", "deltas"), E("d2", "agg"), E("d3", "agg"),
          E("agg", "gate"), E("gate", "ota"), E("gate", "roll")])

if __name__ == "__main__":
    run_all(D)
