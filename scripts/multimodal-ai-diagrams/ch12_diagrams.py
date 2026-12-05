#!/usr/bin/env python3
"""Data Engineering for Multimodal AI, chapter 12 (end-to-end pipelines) diagrams.
Usage: python3 scripts/multimodal-ai-diagrams/ch12_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 12-1: first-generation pipeline with shared ingestion, queue and inference.
D["ch12-first-gen"] = dict(items=[
    N("v", "Голос", 0, 0, "p", 200, 80),
    N("s", "Скриншоты", 0, 120, "p", 200, 80),
    N("t", "Тикеты", 0, 240, "p", 200, 80),
    N("m", "Метрики аккаунта", 0, 360, "p", 200, 80),
    N("ing", "Один сервис приёма\nи одна общая очередь", 340, 120, "r", 260, 200),
    N("fus", "Fusion\nзавязан на сырые\nформаты", 740, 120, "y", 240, 200),
    N("inf", "Один inference-слой:\nвсе модели вместе,\nreal-time и batch", 1120, 120, "q", 280, 200),
    N("ag", "Агент", 1540, 120, "g", 180, 200),
    T("Проблемы: сбой одной modality стопорит остальные | смена формата ломает fusion | scale всех lanes вместе", 0, 500, 18, "#c92a2a"),
    T("Обновление одной модели = redeploy всего inference | batch-задачи тормозят подсказки агенту", 0, 535, 18, "#c92a2a"),
], edges=[E("v", "ing"), E("s", "ing"), E("t", "ing"), E("m", "ing"),
          E("ing", "fus"), E("fus", "inf"), E("inf", "ag")])

# Fig 12-2 + 12-3: production-ready pipeline with isolated lanes and three tiers. Main diagram.
D["ch12-isolated-lanes"] = dict(items=[
    N("v", "Голос", 0, 0, "p", 180, 90),
    N("s", "Экран", 0, 140, "p", 180, 90),
    N("t", "Тикеты, CRM, KB", 0, 280, "p", 180, 90),
    N("a", "Метрики аккаунта", 0, 420, "p", 180, 90),
    N("lv", "Lane: свой приём,\nencoder и топик", 280, 0, "p", 260, 90),
    N("ls", "Lane: свой приём,\nencoder и топик", 280, 140, "p", 260, 90),
    N("lt", "Lane: свой приём,\nencoder и топик", 280, 280, "p", 260, 90),
    N("la", "Lane: свой приём,\nencoder и топик", 280, 420, "p", 260, 90),
    N("cv", "Контракт v3", 640, 0, "y", 200, 90),
    N("cs", "Контракт v2", 640, 140, "y", 200, 90),
    N("ct", "Контракт v4", 640, 280, "y", 200, 90),
    N("ca", "Контракт v1", 640, 420, "y", 200, 90),
    N("fus", "Fusion: consumer group,\nдедупликация по ключу,\nокно прихода, null\nвместо ожидания", 980, 140, "g", 280, 240),
    N("edge", "Edge-tier:\nподсказки агенту\nменьше секунды", 1400, 0, "pu", 260, 100),
    N("batch", "Batch-tier:\nсессия закрыта, данные\nв lake и feature store", 1400, 200, "pu", 260, 110),
    N("ana", "Analytics-tier:\nкластеры проблем,\nпереобучение", 1400, 410, "pu", 260, 100),
    T("Модели подключены через feature store: любую можно заменить, не трогая остальные", 0, 570, 18, "#868e96"),
], edges=[E("v", "lv"), E("s", "ls"), E("t", "lt"), E("a", "la"),
          E("lv", "cv"), E("ls", "cs"), E("lt", "ct"), E("la", "ca"),
          E("cv", "fus"), E("cs", "fus"), E("ct", "fus"), E("ca", "fus"),
          E("fus", "edge"), E("fus", "batch"), E("fus", "ana")])

# Fig 12-3: StreamKit incident-surge architecture (compact version: lanes, fusion bus, edge and cloud tiers).
D["ch12-streamkit-arch"] = dict(items=[
    N("vg", "Voice gateway:\ngRPC или QUIC,\nлокальный буфер", 0, 0, "p", 260, 110),
    N("vis", "Vision lane: кадры,\nCV-ошибки, OCR", 0, 160, "p", 260, 110),
    N("oth", "Метрики, тикеты, CRM,\nKB: свои encoders", 0, 320, "p", 260, 110),
    N("bus", "Fusion bus:\nтолько записи с контрактом,\nстабильный session ID,\nканонический timestamp,\nокна позднего прихода", 400, 80, "y", 330, 230),
    N("edge", "Edge tier: copilot\nKB-статья, sentiment,\nflag эскалации", 860, 0, "g", 300, 130),
    N("cloud", "Cloud tier: lake,\nvector index, feature store,\nкластеры проблем, fine-tuning", 860, 220, "pu", 300, 150),
    N("ci", "CI/CD и feature registry:\nhot-swap и откат", 1340, 220, "q", 280, 150),
], edges=[E("vg", "bus"), E("vis", "bus"), E("oth", "bus"),
          E("bus", "edge"), E("bus", "cloud"), E("cloud", "ci", "обновления")])

# Fig 12-4: contract lifecycle.
D["ch12-contract-lifecycle"] = dict(items=[
    N("enc", "Encoder голоса:\nпубликует записи\nконтракта v3", 0, 0, "p", 280, 110),
    N("reg", "Schema registry:\nencoder регистрирует\nверсию при старте", 0, 240, "y", 280, 110),
    N("gate", "Fusion bus:\nпроверка версии", 460, 110, "q", 320, 170, shape="diamond"),
    N("ok", "Версия известна:\nзапись принята", 940, -20, "g", 320, 100),
    N("adp", "Старая версия:\nадаптер переводит\nв текущую", 940, 140, "y", 320, 110),
    N("rej", "Неизвестная версия:\nreject, причина в логе", 940, 310, "r", 320, 100),
    T("Откат: остановить баговый v3, вернуть dual-write v2, дать записям v3 состариться", 0, 450, 18, "#868e96"),
], edges=[E("enc", "gate"), E("reg", "gate", "версии", dashed=True),
          E("gate", "ok"), E("gate", "adp"), E("gate", "rej")])

# Fig 12-6: queue isolation and back-pressure.
D["ch12-backpressure"] = dict(items=[
    N("qv", "Очередь голоса\nautoscale по lag", 0, 0, "p", 260, 100),
    N("qs", "Очередь экрана:\nbacklog растёт", 0, 150, "r", 260, 100),
    N("qt", "Очередь тикетов\nautoscale по глубине", 0, 300, "p", 260, 100),
    N("fus", "Fusion:\nждёт до 5 секунд,\nпотом печатает сессию\nс null", 480, 110, "g", 300, 220),
    N("cop", "Copilot:\nподсказка по тому,\nчто есть", 1000, 110, "pu", 260, 220),
    N("esc", "Priority lane: эскалации\nидут мимо fusion", 480, 440, "y", 300, 100),
    T("Backpressure локальный: экран тормозит, голос идёт дальше", 0, 440, 18, "#868e96"),
], edges=[E("qv", "fus"), E("qs", "fus"), E("qt", "fus"), E("fus", "cop"),
          E("esc", "cop", "сразу", dashed=True)])

# Fig 12-8: staged asynchronous multimodal RAG.
D["ch12-rag-staged"] = dict(items=[
    N("q", "Новый звонок:\nзапрос к индексу\nпрошлых сессий", 0, 120, "p", 260, 120),
    N("txt", "Волна 1: text-индекс\n(тикеты, KB, заметки)", 460, 0, "g", 300, 100),
    N("av", "Волна 2: индексы\nголоса и экрана", 460, 260, "y", 300, 100),
    N("ui", "Интерфейс агента:\nподсказки появляются\nпо мере готовности", 960, 120, "pu", 300, 120),
    T("Каждая modality: своя версия индекса. Старые embeddings хранятся для отката", 0, 440, 18, "#868e96"),
], edges=[E("q", "txt", "быстро"), E("q", "av", "асинхронно"),
          E("txt", "ui", "около 50 мс"), E("av", "ui", "ещё около 500 мс")])

# Fig 12-11: orchestration timeline (five fusion firings).
D["ch12-orchestration-timeline"] = dict(items=[
    N("f1", "t = 100 мс\nFusion-1\nголос и KB готовы,\nэкрана нет", 0, 0, "p", 260, 130),
    N("f2", "t = 250 мс\nFusion-2\nрастёт frustration", 320, 0, "p", 260, 130),
    N("f3", "t = 505 мс\nFusion-3\nголос degraded,\nэкран и KB готовы", 640, 0, "y", 260, 130),
    N("f4", "t = 2,05 с\nFusion-4\nготовы все три,\nпуть эскалации", 960, 0, "g", 260, 130),
    N("f5", "t = 30,1 с\nFusion-5\nKB обновилась,\nновая статья", 1280, 0, "g", 260, 130),
    T("Правило цикла: используем то, что есть, за то время, что есть, и помним то, что не успели использовать", 0, 190, 18, "#868e96"),
], edges=[E("f1", "f2"), E("f2", "f3"), E("f3", "f4"), E("f4", "f5")])

# Fig 12-12: edge-cloud split.
D["ch12-edge-cloud"] = dict(items=[
    Z("Edge: платформа контакт-центра, миллисекунды", -30, -50, 560, 480),
    Z("Cloud: бэкенд StreamKit, минуты и часы", 890, -50, 560, 480),
    N("orch", "Orchestrator: схема, readiness,\nнагрузка, запуск fusion", 0, 20, "g", 500, 100),
    N("cop", "Copilot: подсказка агенту,\nне ждёт cloud", 0, 180, "pu", 500, 90),
    N("cache", "Локальные KB, веса модели,\nконфиг и feature flags", 0, 330, "y", 500, 90),
    N("lake", "Data lake: снимки состояния,\nлоги, закрытые сессии", 920, 20, "p", 500, 100),
    N("learn", "Learning zone: fine-tuning,\nрейтинг KB, новые embeddings", 920, 180, "q", 500, 90),
    N("pub", "Публикация: веса, KB и\nembeddings в Milvus, конфиг", 920, 330, "y", 500, 90),
], edges=[E("orch", "cop"), E("orch", "lake", "snapshot 10 с"),
          E("lake", "learn"), E("learn", "pub"), E("pub", "cache", "poll: 24 ч, 30 с, 10 мин")])

# Fig 12-17: three observability layers.
D["ch12-observability-layers"] = dict(items=[
    N("l3", "Слой 3. Inference: topic drift, suggestion confidence, ложные эскалации", 0, 0, "pu", 1160, 90),
    N("l2", "Слой 2. Граница fusion: late arrival, schema mismatch, modality null, использование окна", 0, 180, "g", 1160, 90),
    N("a", "Голос:\nASR latency, ошибки,\nconfidence", 0, 380, "p", 270, 110),
    N("b", "Экран:\nlatency encoder,\nсвежесть признаков", 296, 380, "p", 270, 110),
    N("c", "Тикеты:\nlatency приёма,\nошибки схемы", 592, 380, "p", 270, 110),
    N("d", "KB:\nвозраст embeddings,\nlatency поиска", 888, 380, "p", 270, 110),
    T("Слой 1. Каждая lane отдельно", 0, 335, 20, "#1971c2"),
    T("Симптом виден сверху, причину ищем вниз: слой 3 -> слой 2 -> слой 1", 0, 540, 18, "#868e96"),
], edges=[E("a", "l2"), E("b", "l2"), E("c", "l2"), E("d", "l2"), E("l2", "l3")])

# Fig 12-18: shadow mode and safe promotion.
D["ch12-shadow-mode"] = dict(items=[
    N("ev", "Входящие события\nсессий", 0, 150, "p", 240, 110),
    N("prod", "Production: валидация,\nfusion, inference", 380, 0, "g", 300, 100),
    N("dec", "Решения для агентов", 800, 0, "g", 240, 100),
    N("sh", "Shadow lane: те же\nвалидация и fusion\n+ vision-модель", 380, 300, "y", 300, 120),
    N("an", "Отдельный analysis lane:\nна решения не влияет", 800, 300, "y", 300, 100),
    N("ev2", "Ночной offline-анализ:\nсовпадение, расхождения,\nconfidence", 1180, 150, "q", 300, 110),
    N("gate", "Критерии: 7 дней\nподряд > 88%, p95 < 5 с,\nошибки < 2%", 1180, 340, "r", 300, 130),
    N("can", "Canary: 5% сессий", 1180, 560, "pu", 300, 90),
    N("fin", "Production: меняются\nтолько веса fusion", 1180, 720, "g", 300, 100),
], edges=[E("ev", "prod"), E("ev", "sh"), E("prod", "dec"), E("sh", "an"),
          E("dec", "ev2"), E("an", "ev2"), E("ev2", "gate"), E("gate", "can"), E("can", "fin")])

# Fig 12-19: regional deployment with a shared control plane.
D["ch12-regions"] = dict(items=[
    N("cp", "Глобальный control plane: схемы, правила валидации,\nвеса моделей, runbooks. Синхронизация раз в час", 300, 0, "y", 840, 100),
    N("r1", "EMEA, Лондон:\nfusion, inference и planner\nлокально, свои Kafka", 0, 260, "p", 400, 130),
    N("r2", "APAC, Сингапур:\nfusion, inference и planner\nлокально, свои Kafka", 520, 260, "p", 400, 130),
    N("r3", "Americas, Остин:\nfusion, inference и planner\nлокально, свои Kafka", 1040, 260, "p", 400, 130),
    N("gd", "Глобальный dashboard: здоровье всей платформы\n(у каждого региона свой dashboard)", 300, 520, "g", 840, 100),
    T("Session ID несёт регион: все события сессии остаются в нём, межрегиональных вызовов нет", 0, 440, 18, "#868e96"),
], edges=[E("cp", "r1", "sync"), E("cp", "r2", "sync"), E("cp", "r3", "sync"),
          E("r1", "gd"), E("r2", "gd"), E("r3", "gd")])

# Fig 12-21: async upgrade bridge for embeddings.
D["ch12-async-bridge"] = dict(items=[
    N("hist", "Старые embeddings\nтикетов, 768 измерений", 0, 0, "p", 280, 100),
    N("bridge", "Offline-мост: обученная\nматрица 768 -> 1024", 440, 0, "y", 300, 100),
    N("st", "Тикеты в пространстве 1024", 900, 0, "g", 300, 100),
    N("new", "Новые тикеты:\nembedding пишется\nв обоих форматах", 440, 220, "p", 300, 110),
    N("old", "Хранилище 768\n(для старых потребителей)", 0, 220, "p", 280, 110),
    N("voice", "Голос: новая модель,\n1024 измерения", 1300, 220, "p", 300, 110),
    N("fus", "Fusion принимает оба формата,\nпредпочитает 1024", 1100, 430, "g", 300, 110),
], edges=[E("hist", "bridge"), E("bridge", "st"), E("new", "st"), E("new", "old"),
          E("st", "fus"), E("voice", "fus")])

# Fig 12-24: six-stage RCA playbook pipeline.
D["ch12-rca-pipeline"] = dict(items=[
    N("s1", "1. Ingest\nметрики и логи\nотдельно, с проверкой", 0, 0, "p", 240, 130),
    N("s2", "2. Fuse\nпо имени pod,\nокна времени", 300, 0, "p", 240, 130),
    N("s3", "3. Plan\nbaseline, аномалии,\nрекомендации", 600, 0, "y", 240, 130),
    N("s4", "4. Check\nguardrails: confidence,\nлимиты, разрешённые\nдействия", 900, 0, "r", 240, 130),
    N("s5", "5. Act\nсимуляция действий,\naudit log", 1200, 0, "g", 240, 130),
    N("s6", "6. Observe\nотчёт по всему\nзапуску", 1500, 0, "pu", 240, 130),
    T("Те же принципы, что в StreamKit: изоляция, контракты, ограниченное рассуждение, observability", 0, 190, 18, "#868e96"),
], edges=[E("s1", "s2"), E("s2", "s3"), E("s3", "s4"), E("s4", "s5"), E("s5", "s6")])

if __name__ == "__main__":
    run_all(D)
