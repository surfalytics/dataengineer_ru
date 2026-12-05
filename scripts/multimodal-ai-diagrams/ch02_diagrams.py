#!/usr/bin/env python3
"""Data Engineering for Multimodal AI, chapter 2 (data architectures) diagrams.
Usage: python3 scripts/multimodal-ai-diagrams/ch02_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 2-4 (+2-1): embedding and retrieval flow of StreamBuy. Main diagram.
D["ch02-embedding-retrieval"] = dict(items=[
    N("i1", "Фото товаров", 0, 0, "p", 200, 80),
    N("i2", "Кадры видео", 240, 0, "p", 200, 80),
    N("i3", "Чат и отзывы", 480, 0, "p", 200, 80),
    N("i4", "Аудио", 720, 0, "p", 200, 80),
    N("i5", "Цена, склад\n(структурные)", 960, 0, "p", 200, 80),
    N("enc", "Слой encoder: vision-encoder, текстовый encoder, табличные признаки\n(или одна multimodal-модель, которая отдаёт общий embedding)", 0, 180, "y", 1160, 90),
    N("sp", "Общее пространство embedding: полный вектор для популярных товаров,\nсжатый (Matryoshka, binary) для длинного хвоста", 0, 350, "g", 1160, 90),
    N("s1", "1. Фильтры метаданных\n«в наличии», «до $100»", 0, 530, "q", 340, 100),
    N("s2", "2. ANN-индекс\nHNSW или IVF, top-k", 410, 530, "q", 340, 100),
    N("s3", "3. Reranker\nточная оценка, итоговый порядок", 820, 530, "q", 340, 100),
    N("out", "Рекомендации и результаты поиска в рамках бюджета latency", 0, 710, "pu", 1160, 80),
    N("on", "Online: стриминг обновляет индекс для горячих товаров", 0, 860, "y", 560, 80),
    N("off", "Offline: полный пересчёт embedding и пересборка индекса при смене модели", 600, 860, "r", 560, 80),
], edges=[E("i1", "enc"), E("i2", "enc"), E("i3", "enc"), E("i4", "enc"), E("i5", "enc"),
          E("enc", "sp"), E("sp", "s1"), E("s1", "s2"), E("s2", "s3"), E("s3", "out"),
          E("on", "out", dashed=True), E("off", "out", dashed=True)])

# Fig 2-2: three ANN strategies side by side.
D["ch02-ann-strategies"] = dict(items=[
    T("HNSW", 130, -50, 24, "#1971c2"), T("IVF", 560, -50, 24, "#1971c2"), T("DiskANN", 960, -50, 24, "#1971c2"),
    N("h1", "Верхний слой:\nнемного длинных связей", 0, 0, "p", 340, 90),
    N("h2", "Средние слои:\nсвязей больше", 0, 150, "p", 340, 90),
    N("h3", "Нижний слой:\nточный сосед", 0, 300, "p", 340, 90),
    N("v1", "Пространство разбито на кластеры\n(центроиды C1-C4)", 440, 0, "y", 340, 90),
    N("v2", "Запрос смотрит только\nближайшие центроиды", 440, 150, "y", 340, 90),
    N("v3", "Меньше просмотров,\nчуть ниже recall", 440, 300, "y", 340, 90),
    N("d1", "RAM: малый граф навигации", 880, 0, "g", 340, 90),
    N("d2", "SSD: сами векторы", 880, 150, "g", 340, 90),
    N("d3", "Миллиарды векторов\nбез огромной памяти", 880, 300, "g", 340, 90),
    N("t1", "Баланс recall и latency", 0, 470, "q", 340, 70),
    N("t2", "Дешёвый поиск, recall ниже", 440, 470, "q", 340, 70),
    N("t3", "Дешёвый масштаб, диск медленнее RAM", 880, 470, "q", 340, 70),
], edges=[E("h1", "h2"), E("h2", "h3"), E("v1", "v2"), E("v2", "v3"), E("d1", "d2"), E("d2", "d3")])

# Fig 2-3: composable lakehouse stack.
D["ch02-lakehouse"] = dict(items=[
    N("app", "Приложения: поиск, рекомендации, аналитика, обучение", 0, 0, "pu", 1000, 80),
    N("api", "Единый API: приложение не знает, какой индекс отвечает", 0, 130, "q", 1000, 80),
    N("cmp", "Compute и обработка: streaming, кэши, распределённая подготовка, признаки, обучение", 0, 260, "y", 1000, 90),
    N("idx", "Индексы: векторные, полнотекстовые, фильтры метаданных (гибридные запросы)", 0, 400, "g", 1000, 90),
    N("tbl", "Формат таблиц: Delta Lake / Iceberg / Hudi: ACID, версии, schema evolution", 0, 540, "p", 1000, 90),
    N("obj", "Object storage: сырые медиа, embeddings, метаданные", 0, 680, "p", 1000, 80),
], edges=[E("obj", "tbl"), E("tbl", "idx"), E("idx", "cmp"), E("cmp", "api"), E("api", "app")])

# Fig 2-5: container stack of StreamBuy (six layers).
D["ch02-container-stack"] = dict(items=[
    N("l6", "6. Приложения: поиск, рекомендации, UI", 0, 0, "pu", 1000, 80),
    N("l5", "5. API и сообщения: REST, gRPC, Kafka, Arrow Flight", 0, 130, "q", 1000, 80),
    N("p1", "Pod текста (NLP)\nCPU", 0, 270, "g", 310, 100),
    N("p2", "Pod видео и картинок\nGPU, CUDA", 345, 270, "g", 310, 100),
    N("p3", "Pod аудио (Whisper)\nпотоковая конфигурация", 690, 270, "g", 310, 100),
    N("l3", "3. Изоляция зависимостей: CUDA, ffmpeg, libsndfile, tokenizers", 0, 420, "y", 1000, 80),
    N("l2", "2. Container runtime: Docker / CRI", 0, 550, "p", 1000, 80),
    N("l1", "1. Узлы и железо: CPU, GPU, memory-optimized", 0, 680, "p", 1000, 80),
    T("Развёртывание идёт снизу вверх, данные текут сверху вниз", 0, 800, 18, "#868e96"),
], edges=[E("l1", "l2"), E("l2", "l3"), E("l3", "p2"), E("p2", "l5"), E("l5", "l6")])

# Fig 2-7: streaming ingestion.
D["ch02-streaming-ingestion"] = dict(items=[
    N("e1", "Кадры видео", 0, 0, "p", 260, 80),
    N("e2", "Сообщения чата", 330, 0, "p", 260, 80),
    N("e3", "Транзакции", 660, 0, "p", 260, 80),
    N("log", "Стриминговый backbone: надёжный лог и broker, доставка без потерь", 0, 160, "y", 920, 90),
    N("proc", "Stateful stream processing: привязка чата к товару в кадре, отсев шумных кадров", 0, 310, "g", 920, 90),
    N("geo", "Geo-replication и партиционирование: зрители в Токио и Лондоне", 0, 460, "q", 920, 90),
    N("out", "Embedding-сервисы и pods Kubernetes", 0, 610, "pu", 920, 80),
], edges=[E("e1", "log"), E("e2", "log"), E("e3", "log"), E("log", "proc"), E("proc", "geo"), E("geo", "out")])

# Fig 2-8: four scaling strategies, 2x2.
D["ch02-scaling"] = dict(items=[
    N("h", "Горизонтальное:\nбольше pods параллельно\n(stateless inference)", 0, 0, "p", 400, 130),
    N("v", "Вертикальное:\nбольше GPU и RAM на узле\n(монолитная VLM)", 480, 0, "y", 400, 130),
    N("c", "Кластерное:\nотдельный кластер на modality\n(видео не мешает тексту)", 0, 210, "g", 400, 130),
    N("a", "Autoscaling:\nHPA и cluster autoscaler\nпо живым метрикам", 480, 210, "q", 400, 130),
    N("sla", "Все четыре вместе под бюджетом latency и SLA", 0, 410, "pu", 880, 80),
], edges=[E("h", "v", dashed=True), E("c", "a", dashed=True), E("h", "c", dashed=True), E("v", "a", dashed=True),
          E("c", "sla"), E("a", "sla")])

# Fig 2-9: observability stack.
D["ch02-observability"] = dict(items=[
    N("d", "4. Dashboards и alerts: бюджет latency, SLA, аномалии (влияние на бизнес)", 0, 0, "pu", 1000, 80),
    N("t", "3. Distributed tracing: путь одного события через embedding, join, рекомендацию", 0, 130, "q", 1000, 80),
    N("i", "2. Index probes: свежесть embedding, баланс кластеров, latency поиска", 0, 260, "y", 1000, 80),
    N("p", "1. Telemetry pipelines: видео, текст, аудио, таблицы, метрики железа", 0, 390, "p", 1000, 80),
], edges=[E("p", "i"), E("i", "t"), E("t", "d")])

# Fig 2-11: data mesh of StreamBuy.
D["ch02-data-mesh"] = dict(items=[
    N("g", "Federated governance: общие правила безопасности и privacy, автономия доменов", 0, 0, "r", 1180, 80),
    N("m", "Общий слой моделей и аналитики: рекомендации, персонализация, тренды", 0, 150, "pu", 1180, 80),
    N("d1", "Домен вовлечения\nuser behavior API", 0, 310, "g", 270, 110),
    N("d2", "Домен каталога\nproduct metadata API\n(+ embeddings)", 300, 310, "g", 270, 110),
    N("d3", "Домен маркетинга\ncampaign metrics API", 600, 310, "g", 270, 110),
    N("d4", "Домен транзакций\ntransactions API", 900, 310, "g", 280, 110),
], edges=[E("d1", "m"), E("d2", "m"), E("d3", "m"), E("d4", "m"), E("g", "m", dashed=True)])

if __name__ == "__main__":
    run_all(D)
