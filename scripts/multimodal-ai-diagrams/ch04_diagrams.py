#!/usr/bin/env python3
"""Data Engineering for Multimodal AI, chapter 4 (ingestion and transformation) diagrams.
Usage: python3 scripts/multimodal-ai-diagrams/ch04_diagrams.py [name ...]  (no args = all)
Needs excb.py in this folder."""
from excb import N, E, Z, T, run_all

D = {}

# Fig 4-1: reference multimodal ingestion pipeline. Main diagram.
D["ch04-reference-pipeline"] = dict(items=[
    N("cur", "1. Curation\nфильтр, проверка,\nприоритет входов", 0, 0, "p", 270, 110),
    N("tr", "2. Transformation\nи annotation\nочистка, метаданные", 330, 0, "p", 270, 110),
    N("emb", "3. Embeddings\nодно пространство\nдля всех modalities", 660, 0, "y", 270, 110),
    N("vs", "4. Vector store\nпоиск по сходству,\nпамять для AI-приложений", 990, 0, "g", 300, 110),
    N("orch", "Orchestration: зависимости, порядок, retry, параллелизм", 0, 230, "pu", 600, 90),
    T("Логика одна у всех систем. Различается реализация: traditional, hybrid или agentic.", 0, 360, 18, "#868e96"),
], edges=[E("cur", "tr"), E("tr", "emb"), E("emb", "vs"),
          E("orch", "cur", dashed=True), E("orch", "tr", dashed=True)])

# Fig 4-2, 4-3, 4-4: traditional -> hybrid (modernization path).
D["ch04-modernization"] = dict(items=[
    T("Traditional (ETL)", 0, -50, 22, "#e03131"),
    T("Hybrid AI", 700, -50, 22, "#2f9e44"),
    N("l1", "Приём: batch по расписанию,\nбольшие staging-таблицы", 0, 0, "r", 520, 100),
    N("r1", "Приём: streaming для новых данных,\nbatch для reprocessing и backfill", 700, 0, "g", 520, 100),
    N("l2", "Признаки: свои для каждой modality\n(TF-IDF, HOG, PCA), без fusion", 0, 150, "r", 520, 100),
    N("r2", "Признаки: embeddings в общем\nпространстве + cross-modal fusion", 700, 150, "g", 520, 100),
    N("l3", "Orchestration: фиксированные DAG,\ncron, ручной разбор сбоев", 0, 300, "r", 520, 100),
    N("r3", "Orchestration: запуск по событию,\nавто-retry, масштаб вширь", 700, 300, "g", 520, 100),
    N("l4", "Хранение: реляционные таблицы\nи ссылки на файлы", 0, 450, "r", 520, 100),
    N("r4", "Хранение: обычная база для структур\n+ vector database для embeddings", 700, 450, "g", 520, 100),
], edges=[E("l1", "r1"), E("l2", "r2"), E("l3", "r3"), E("l4", "r4")])

# Fig 4-5: agentic pipeline, closed loop.
D["ch04-agentic-loop"] = dict(items=[
    N("pol", "Pipeline policy agent\nрешает только внутри guardrails\nи заданных метрик", 430, 0, "pu", 560, 110),
    N("a1", "Curation agent\nотбор по learned-политикам", 0, 250, "p", 250, 110),
    N("a2", "Transformation agent\nвыбор модели под modality", 290, 250, "p", 250, 110),
    N("a3", "Orchestration agent\nмаршруты, concurrency, retry", 580, 250, "p", 250, 110),
    N("a4", "Embedding lifecycle\nкогда пересчитать vectors", 870, 250, "y", 250, 110),
    N("a5", "Retrieval evaluation\nкачество поиска", 1160, 250, "y", 250, 110),
    T("Вниз: пороги, модели, маршруты", 0, 150, 18, "#1971c2"),
    T("Вверх: сигналы качества", 1010, 150, 18, "#e8590c"),
    T("Без стрелок вверх система просто автоматизирована. С ними она оптимизирует себя.", 0, 420, 18, "#868e96"),
], edges=[E("pol", "a1"), E("pol", "a2"), E("pol", "a3"),
          E("a4", "pol", dashed=True), E("a5", "pol", dashed=True)])

# Fig 4-7: ETL vs ELT decision tree.
D["ch04-elt-decision"] = dict(items=[
    N("q1", "Данные структурные,\nсхема стабильная?", 0, 0, "q", 420, 200, shape="diamond"),
    N("q2", "Строгая регуляция\n(финансы, медицина)?", 600, 0, "q", 420, 200, shape="diamond"),
    N("etl", "ETL:\nпроверка до записи", 1200, 50, "y", 300, 100),
    N("elt", "ELT: сначала extract и load,\ntransform по требованию", 560, 330, "g", 500, 110),
    T("Схема меняется, модели обновляются, нужен replay: всегда ELT", 0, 480, 18, "#2f9e44"),
], edges=[E("q1", "q2", "да"), E("q2", "etl", "да"), E("q1", "elt", "нет"), E("q2", "elt", "нет")])

# Fig 4-9: schema evolution in ELT.
D["ch04-schema-evolution"] = dict(items=[
    N("reg", "Schema registry\ntext: v1 -> v2\nsensor: v1 -> v2\nimage, audio: без изменений", 365, -240, "q", 360, 140),
    N("raw", "Raw layer\nотзывы, фото, сенсоры, аудио\nнеизменяемы, версия записана", 0, 0, "p", 330, 160),
    N("fs", "Feature store\nпредставления, у каждого\nверсия схемы, которая\nих создала", 730, 0, "g", 330, 160),
    T("Меняется только интерпретация: raw остаётся на месте", 130, 220, 18, "#868e96"),
], edges=[E("raw", "fs", "retransformation"), E("reg", "fs", "версия схемы", dashed=True)])

# Fig 4-10: dead letter architecture, DLQ partitioned by modality.
D["ch04-dlq"] = dict(items=[
    N("in", "Входящий\nсигнал", 0, 115, "p", 220, 100),
    N("val", "Проверка\nпо modality", 300, 80, "q", 320, 170, shape="diamond"),
    N("ok", "Transform и embed\nзатем vector store", 760, 0, "g", 460, 100),
    N("dlq", "Dead letter queue: по очереди на modality\nimage: resolution below 640px\ntext: language mismatch\naudio: low confidence transcription\nsensor: out of operational bounds", 760, 330, "r", 460, 200),
    N("re", "Reprocessing: после обновления\nмодели, порога или ручной проверки", 0, 420, "y", 460, 100),
], edges=[E("in", "val"), E("val", "ok", "прошла"), E("val", "dlq", "не прошла"),
          E("dlq", "re"), E("re", "val", "повторно", dashed=True)])

# Fig 4-11: integrity, transformation, annotation for one ByteEats interaction.
D["ch04-integrity-annotation"] = dict(items=[
    N("i1", "Отзыв\n«cold ramen»", 0, 0, "p", 300, 90),
    N("i2", "Фото\nбоула", 330, 0, "p", 300, 90),
    N("i3", "Телеметрия\nфритюрницы", 660, 0, "p", 300, 90),
    N("i4", "Звонок в\nподдержку", 990, 0, "p", 300, 90),
    N("v", "Проверка: каждая modality отдельно", 0, 180, "q", 1290, 80),
    N("t", "Transformation: sentiment, plating score, drift-событие, расшифровка + embeddings", 0, 330, "y", 1290, 90),
    N("a", "Annotation и alignment: общая таксономия, ключ order_id", 0, 490, "g", 1290, 90),
    N("rec", "Один semantic record: единая метка «еда остыла» вместо четырёх отдельных сигналов", 0, 650, "pu", 1290, 100),
], edges=[E("i1", "v"), E("i2", "v"), E("i3", "v"), E("i4", "v"),
          E("v", "t"), E("t", "a"), E("a", "rec")])

# Fig 4-12: build flow of the ByteEats core operations playbook.
D["ch04-build-flow"] = dict(items=[
    N("s1", "1. Order API\nзаказ в JSON-файл", 0, 0, "p", 220, 110),
    N("s2", "2. Robot trigger\nлог действий робота", 260, 0, "p", 220, 110),
    N("s3", "3. Видео\nпризнаки и сигнал\nготовности", 520, 0, "p", 220, 110),
    N("s4", "4. QA\nсравнение\nс эталоном", 780, 0, "y", 220, 110),
    N("s5", "5. Embeddings\nOpenCV + PCA", 1040, 0, "y", 220, 110),
    N("s6", "6. Similarity search\nпохожие блюда", 1300, 0, "g", 220, 110),
    N("fb", "Эталонные изображения и стандарты качества", 650, 230, "pu", 500, 90),
    T("Между шагами файлы. В production их заменяет message broker, логика та же.", 0, 380, 18, "#868e96"),
], edges=[E("s1", "s2"), E("s2", "s3"), E("s3", "s4"), E("s4", "s5"), E("s5", "s6"),
          E("s6", "fb", dashed=True), E("fb", "s4", dashed=True)])

if __name__ == "__main__":
    run_all(D)
