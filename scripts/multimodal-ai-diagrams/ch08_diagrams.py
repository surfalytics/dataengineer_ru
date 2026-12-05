#!/usr/bin/env python3
"""Data Engineering for Multimodal AI, chapter 8 (MLOps) diagrams.
Usage: python3 scripts/multimodal-ai-diagrams/ch08_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 8-1: end-to-end MLOps lifecycle. Main diagram. Snake: row 1 left to right, row 2 right to left, row 3.
D["ch08-lifecycle"] = dict(items=[
    N("ing", "1. Ingestion\nstream + batch, envelope:\ntimestamp, схема, hash", 0, 0, "p", 330, 110),
    N("lake", "2. Versioned data lake\nCOW: снимки, ветки,\nrollback", 430, 0, "p", 330, 110),
    N("fs", "3. Feature store\nодна логика для обучения\nи inference", 860, 0, "y", 330, 110),
    N("trk", "4. Обучение + experiment tracker\ndata hash, code hash,\nconfig hash", 860, 230, "g", 330, 110),
    N("cicd", "5. CI/CD и promotion\nтесты, ворота качества,\nподписанный контейнер", 430, 230, "g", 330, 110),
    N("dep", "6. Progressive deployment\ncanary, blue/green,\nshadow", 0, 230, "g", 330, 110),
    N("mon", "7. Monitoring\nsemantic drift\nпо каждой modality", 0, 460, "r", 330, 110),
    N("ret", "8. Переобучение\nтолько по сигналу drift", 860, 460, "q", 330, 110),
    T("нет расписания и тикета: решает сигнал drift", 440, 495, 18, "#868e96"),
], edges=[E("ing", "lake"), E("lake", "fs"), E("fs", "trk"), E("trk", "cicd"), E("cicd", "dep"),
          E("dep", "mon"), E("mon", "ret"), E("ret", "trk", "новый запуск из\nпоследнего стабильного commit")])

# Fig 8-2: CI/CD pipeline.
D["ch08-cicd"] = dict(items=[
    N("git", "Git: код модели,\nпайплайны, схемы,\nинфраструктура как код", 0, 0, "p", 330, 110),
    N("ci", "CI: unit-тесты,\nпроверка схем,\nintegration-тесты", 430, 0, "y", 330, 110),
    N("ev", "Обучение и оценка:\nсравнение с моделью\nв production", 860, 0, "y", 330, 110),
    N("pack", "Контейнер:\nподпись, artifact\nregistry", 860, 230, "g", 330, 110),
    N("can", "Canary: shadow inference\nна живых данных,\nметрики в реальном времени", 430, 230, "g", 330, 110),
    N("roll", "Progressive rollout:\nтрафик на новую\nверсию", 0, 230, "g", 330, 110),
    N("back", "Rollback на прошлую версию,\nзапись аномалии\nдля разбора человеком", 430, 460, "r", 330, 110),
    T("Код, схемы и преобразования данных идут через одни и те же ворота.", 0, 640, 18, "#868e96"),
], edges=[E("git", "ci", "PR"), E("ci", "ev", "ОК"), E("ev", "pack", "пороги выполнены"),
          E("pack", "can"), E("can", "roll", "ОК"), E("can", "back", "расхождение", dashed=True)])

# Fig 8-3: lineage graph of data versioning and experiment tracking.
D["ch08-lineage"] = dict(items=[
    N("v", "video\nv2.3", 0, 0, "p", 300, 90),
    N("a", "audio\nv1.8", 330, 0, "p", 300, 90),
    N("i", "IMU\nv3.1", 660, 0, "p", 300, 90),
    N("t", "text\nv1.0", 990, 0, "p", 300, 90),
    N("al", "Alignment DAG (тоже с версией): интерполяторы, окна join, синхронизаторы", 0, 190, "y", 1290, 90),
    N("ds", "Датасет с тегом\nlbm_dataset_v23", 0, 380, "g", 400, 100),
    N("code", "Снимок кода\nмодели", 450, 380, "g", 400, 100),
    N("cfg", "Вектор\nгиперпараметров", 900, 380, "g", 390, 100),
    N("ex", "Эксперимент = (data hash, code hash, config hash): запись, которую можно запросить, сравнить и повторить", 0, 580, "q", 1290, 100),
    N("mod", "Модель в registry: от неё можно пройти назад по графу до каждого входа", 0, 780, "pu", 1290, 90),
], edges=[E("v", "al"), E("a", "al"), E("i", "al"), E("t", "al"), E("al", "ds"),
          E("ds", "ex"), E("code", "ex"), E("cfg", "ex"), E("ex", "mod")])

# Fig 8-4: automated retraining loop.
D["ch08-retraining"] = dict(items=[
    N("prod", "Модель в production:\ntelemetry с каждого\ninference", 0, 0, "p", 330, 110),
    N("sen", "Drift sentinels, по одному\nна modality: Фреше (видео),\nKL (аудио), perplexity (текст)", 430, 0, "y", 400, 110),
    N("q1", "Drift выше порога\nв нескольких\nокнах подряд?", 900, -40, "q", 420, 190, shape="diamond"),
    N("fork", "Ветка от последнего\nстабильного commit\ndata lake", 930, 290, "g", 330, 110),
    N("ds", "Свежий датасет через тот\nже alignment DAG", 480, 290, "g", 330, 110),
    N("tr", "Обучение с полным\nlineage в tracker", 0, 290, "g", 330, 110),
    N("evl", "Оценка против\nmodel в production", 0, 500, "g", 330, 110),
    N("q2", "Новая модель\nлучше?", 480, 480, "q", 330, 130, shape="diamond"),
    N("yes", "Идёт в CI/CD\npromotion", 930, 490, "g", 330, 110),
    N("no", "Запись в лог и triage,\nmodel в production остаётся", 440, 700, "r", 410, 100),
], edges=[E("prod", "sen"), E("sen", "q1"), E("q1", "fork", "да"), E("fork", "ds"), E("ds", "tr"),
          E("tr", "evl"), E("evl", "q2"), E("q2", "yes", "да"), E("q2", "no", "нет")])

# Fig 8-5: temporal alignment.
D["ch08-alignment"] = dict(items=[
    N("v", "Видео\n30 FPS", 0, 0, "p", 330, 90),
    N("a", "Аудио\n16 kHz", 450, 0, "p", 330, 90),
    N("i", "IMU\n100 Hz", 900, 0, "p", 330, 90),
    N("fe", "Frame extractor:\nближайший кадр\nв допуске ±250 мс", 0, 190, "y", 330, 110),
    N("se", "Spectral encoder:\nаудио в представление\nфиксированного размера", 450, 190, "y", 330, 110),
    N("ii", "IMU interpolator:\nзначение датчика ровно\nв целевую метку", 900, 190, "y", 330, 110),
    N("j", "Alignment joiner: inner join с допусками.\nНет валидных данных от одной modality: примера нет.", 0, 400, "g", 1230, 100),
    N("ex", "Составной пример с синтетическим ID: версия, аудит, lineage до каждого входа", 0, 600, "pu", 1230, 90),
], edges=[E("v", "fe"), E("a", "se"), E("i", "ii"), E("fe", "j"), E("se", "j"), E("ii", "j"), E("j", "ex")])

# Fig 8-6: feature store split architecture.
D["ch08-feature-store"] = dict(items=[
    N("emb", "Слитые embedding: видео, аудио, сенсоры", 250, 0, "p", 600, 90),
    N("pipe", "Один feature pipeline: одна логика преобразования, одни схемы по modality", 250, 190, "y", 600, 100),
    N("off", "Offline store\nпакетные чтения", 0, 400, "g", 420, 100),
    N("on", "Online store\nключ-значение, < 100 мс", 680, 400, "g", 420, 100),
    N("tr", "Обучение, backfill,\nпереобучение", 0, 600, "pu", 420, 100),
    N("inf", "Живой inference", 680, 600, "pu", 420, 100),
], edges=[E("emb", "pipe"), E("pipe", "off", "запись"), E("pipe", "on", "запись"),
          E("off", "tr"), E("on", "inf")])

# Fig 8-7: six-layer validation (a building, top = layer 6).
D["ch08-validation"] = dict(items=[
    N("l6", "Слой 6. Semantic monitoring: непрерывно после deployment", 0, 0, "r", 1000, 80),
    N("l5", "Слой 5. Scenario regression: многоминутные сценарии через весь стек, latency и память", 0, 130, "q", 1000, 80),
    N("l4", "Слой 4. Adversarial: противоречивые входы, модель должна выразить неуверенность", 0, 260, "pu", 1000, 80),
    N("l3", "Слой 3. Integration: слияние modality, окна alignment, размерность тензоров", 0, 390, "g", 1000, 80),
    N("l2", "Слой 2. Unit: преобразование каждой modality отдельно, одинаковый результат везде", 0, 520, "y", 1000, 80),
    N("l1", "Слой 1. Schema validation: типы, поля метаданных, timestamp на входе", 0, 650, "p", 1000, 80),
    T("Каждый слой ловит то, что не видят нижние. Если слой 1 сломан, верхним верить нельзя.", 0, 770, 18, "#868e96"),
], edges=[])

# Fig 8-8: observability stack.
D["ch08-observability"] = dict(items=[
    N("o1", "1. Infrastructure metrics: CPU, latency, throughput отдельно по каждой modality", 0, 0, "p", 1100, 80),
    N("o2", "2. Data quality: нарушения схемы, missing modality в реальном времени", 0, 150, "y", 1100, 80),
    N("o3", "3. Semantic drift: расстояния между текущими и историческими embedding", 0, 300, "g", 1100, 80),
    N("o4", "4. Prediction behavior: энтропия уверенности, доля отказов, согласие с shadow baseline", 0, 450, "q", 1100, 80),
    N("o5", "5. Alerting и response", 0, 600, "r", 1100, 70),
    N("r1", "Pager:\nсбой инфраструктуры", 0, 760, "pu", 350, 90),
    N("r2", "Запуск переобучения:\nsemantic drift", 375, 760, "pu", 350, 90),
    N("r3", "Incident log:\nаномалии предсказаний", 750, 760, "pu", 350, 90),
], edges=[E("o1", "o2"), E("o2", "o3"), E("o3", "o4"), E("o4", "o5"),
          E("o5", "r1"), E("o5", "r2"), E("o5", "r3")])

# Fig 8-12: playbook DAG.
D["ch08-dag"] = dict(items=[
    N("ing", "Ingestion\nвидео и INS", 0, 0, "p", 330, 100),
    N("fea", "Feature extraction\nокна INS, видео", 430, 0, "p", 330, 100),
    N("ali", "Temporal alignment", 860, 0, "p", 330, 100),
    N("dd", "drift_detector:\ndrift выше\nпорога?", 840, 190, "q", 370, 130, shape="diamond"),
    N("tr", "train_model", 430, 205, "g", 280, 100),
    N("evl", "Оценка и\nворота качества", 0, 205, "g", 330, 100),
    N("dep", "Deploy\nAPI предсказаний", 0, 420, "g", 330, 100),
    N("skip", "Переобучение пропущено:\nмодель остаётся", 860, 420, "r", 330, 100),
], edges=[E("ing", "fea"), E("fea", "ali"), E("ali", "dd"), E("dd", "tr", "да"),
          E("tr", "evl"), E("evl", "dep", "лучше"), E("dd", "skip", "нет")])

if __name__ == "__main__":
    run_all(D)
