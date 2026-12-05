#!/usr/bin/env python3
"""Data Engineering for Multimodal AI, chapter 1 (the landscape) diagrams.
Usage: python3 scripts/multimodal-ai-diagrams/ch01_diagrams.py [name ...]  (no args = all)
Needs excb.py in this folder (copy from scripts/data-quality-fundamentals-diagrams/, change OUT and scene prefix)."""
from excb import N, E, Z, T, run_all

D = {}

# Fig 1-1: Granite semantic layer architecture. Main diagram.
D["ch01-semantic-layer"] = dict(items=[
    T("1. Источники: каждая modality приходит в своём виде", 0, -50, 20, "#1971c2"),
    N("s1", "Таблицы EHR\n(структурные)", 0, 0, "p", 240, 90),
    N("s2", "Снимки\n(X-ray, MRI, CT)", 280, 0, "p", 240, 90),
    N("s3", "Заметки врачей\nи расшифровки", 560, 0, "p", 240, 90),
    N("s4", "Сенсоры ICU\nи носимые устройства", 840, 0, "p", 240, 90),
    N("s5", "Страховые claims\nи авторизации", 1120, 0, "p", 240, 90),
    N("feat", "2. Слой признаков и метаданных: embeddings, единое время, provenance, метаданные", 0, 200, "y", 1360, 90),
    N("sem", "3. Semantic layer: entity resolution, связи между фактами, cross-modal joins, онтология", 0, 400, "g", 1360, 110),
    N("d1", "Клиническая\nсортировка (triage)", 100, 620, "pu", 300, 90),
    N("d2", "Claims\nadjudication", 530, 620, "pu", 300, 90),
    N("d3", "Оптимизация\nресурсов", 960, 620, "pu", 300, 90),
    T("4. Интерфейсы решений: AI-агенты и люди видят один и тот же объединённый контекст", 120, 740, 20, "#1971c2"),
], edges=[E("s1", "feat"), E("s2", "feat"), E("s3", "feat"), E("s4", "feat"), E("s5", "feat"),
          E("feat", "sem"), E("sem", "d1"), E("sem", "d2"), E("sem", "d3")])

# Fig 1-2: a minimal multimodal data contract.
D["ch01-data-contract"] = dict(items=[
    N("fields", "Обязательные поля (6):\nentity_id, encounter_id, modality,\ntimestamp, provenance, quality_score", 330, -60, "y", 420, 120),
    N("rec", "Входящая запись:\nснимок, заметка\nили поток vitals", 0, 200, "p", 250, 110),
    N("gate", "Data contract:\nпроверка при приёме", 340, 170, "q", 400, 170, shape="diamond"),
    N("ok", "Принято:\nидёт в слой признаков", 900, 20, "g", 340, 100),
    N("qr", "quality_score < 0.3:\nавтоматический карантин", 900, 200, "y", 340, 100),
    N("rej", "Нет полей, неизвестный entity_id,\ntimestamp дальше 24 ч:\nreject, причина в логе,\nзапись в очередь на проверку", 900, 380, "r", 340, 140),
], edges=[E("fields", "gate", "правила", dashed=True), E("rec", "gate"),
          E("gate", "ok", "ок"), E("gate", "qr"), E("gate", "rej", "нарушение")])

# Fig 1-4: Granite layered cloud-native architecture (six layers; the four cloud-native principles of Fig 1-3 are a table in the text).
D["ch01-granite-layers"] = dict(items=[
    N("l1", "1. Ingestion: потоки (ICU, заметки) | object storage (снимки в S3) | batch-загрузка (EHR, claims)", 0, 0, "p", 1000, 90),
    N("l2", "2. Обработка по modality: NLP (заметки) | CV (снимки) | ASR (аудио) | time series (vitals)\nкаждый сервис масштабируется отдельно", 0, 150, "p", 1000, 100),
    N("l3", "3. Единый слой признаков: patient_id, timestamp, provenance, ссылка на embedding\nворота data contract", 0, 310, "y", 1000, 100),
    N("l4", "4. Semantic integration: гибридный индекс (vector search + graph database) и entity resolution", 0, 470, "g", 1000, 90),
    N("l5", "5. Serving: triage-агенты, claims adjudication, оптимизация ресурсов\nодин объединённый контекст для всех", 0, 620, "pu", 1000, 100),
    N("l6", "6. Feedback loop: правки врачей, онтология, переобучение, повторный deploy\nlineage и governance на каждом шаге", 0, 780, "q", 1000, 100),
    T("ВНИЗ идёт поток данных. Правки из слоя 6 возвращаются в онтологию, признаки и модели слоёв 1-4.", 0, 910, 18, "#868e96"),
], edges=[E("l1", "l2"), E("l2", "l3"), E("l3", "l4"), E("l4", "l5"), E("l5", "l6")])

# Fig 1-5: nine-stage lifecycle as a loop.
D["ch01-lifecycle"] = dict(items=[
    N("s1", "1. Ingestion\nприём из источников", 0, 0, "p", 270, 100),
    N("s2", "2. Staging\nхранение под каждую\nmodality, tiering", 360, 0, "p", 270, 100),
    N("s3", "3. Core processing\nNLP, CV, ASR\nпараллельно", 720, 0, "p", 270, 100),
    N("s4", "4. Feature engineering\ncross-modal признаки,\nfeature store", 1080, 0, "y", 270, 100),
    N("s5", "5. Model serving\nпредсказание и\nдоказательства", 1080, 200, "g", 270, 100),
    N("s6", "6. Continuous learning\nправки и drift-сигналы", 1080, 400, "q", 270, 100),
    N("s7", "7. Переобучение\nна исправленных\nданных", 720, 400, "q", 270, 100),
    N("s8", "8. Deployment\nновая модель через\ncanary", 360, 400, "q", 270, 100),
    N("s9", "9. Monitoring\nи анализ: drift,\nlatency, throughput", 0, 400, "r", 270, 100),
    N("sem", "Semantic layer связывает все девять стадий в одно целое: везде один и тот же контекст", 0, 570, "g", 1350, 80),
], edges=[E("s1", "s2"), E("s2", "s3"), E("s3", "s4"), E("s4", "s5"), E("s5", "s6"),
          E("s6", "s7"), E("s7", "s8"), E("s8", "s9"), E("s9", "s1", "обратная связь", dashed=True)])

if __name__ == "__main__":
    run_all(D)
