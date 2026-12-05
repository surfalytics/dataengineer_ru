#!/usr/bin/env python3
"""Data Engineering for Multimodal AI, chapter 11 (governance, security, responsible AI) diagrams.
Usage: python3 scripts/multimodal-ai-diagrams/ch11_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 11-1: governance architecture. Main diagram.
D["ch11-governance-architecture"] = dict(items=[
    N("l1", "1. Ingestion: lineage capture ставит на каждый актив\nисточник, время и событие. Выдаются policy tags:\nmodality, правила, регион", 0, 0, "p", 760, 110),
    N("l2", "2. Региональное хранение и обработка:\nкадр с тегом EU не попадёт на узел в US", 0, 190, "y", 760, 100),
    N("l3", "3. Модель и inference: перед загрузкой актива\nв обучение или запрос система смотрит каталог.\nПолитика говорит «нет» - задача не стартует", 0, 370, "g", 760, 120),
    N("l4", "4. Аудит и отчёты о соответствии:\nпо запросу восстанавливают путь любого актива", 0, 570, "pu", 760, 100),
    N("cat", "Каталог метаданных:\nисточник, modality, формат,\nтеги, связи, model card\nи datasheet", 920, 190, "db", 340, 160),
    T("Сверху вниз идёт поток данных. Теги едут вместе с данными на каждом шаге.", 0, 720, 18, "#868e96"),
], edges=[E("l1", "l2"), E("l2", "l3"), E("l3", "l4"), E("cat", "l2", "теги", dashed=True)])

# Fig 11-2: multimodal explainability stack.
D["ch11-explainability-stack"] = dict(items=[
    N("dec", "Решение: робот отклонил посылку", 330, 0, "r", 420, 80),
    N("c1", "Вклад по modality\nЧто дала каждая modality:\nкамера, штрихкод или весы?", 0, 200, "p", 360, 130),
    N("c2", "Cross-modal взаимодействие\nКак modalities влияли друг на друга:\nне перевесил ли шумный вход?", 420, 200, "y", 360, 130),
    N("c3", "Во времени\nКакие признаки и когда\nсработали: кадр 10 или кадр 15?", 840, 200, "g", 360, 130),
    N("t1", "attention maps, Grad-CAM, SHAP", 0, 400, "n", 360, 70),
    N("t2", "ablation studies, causal tracing", 420, 400, "n", 360, 70),
    N("t3", "разбор по кадрам и окнам времени", 840, 400, "n", 360, 70),
    N("out", "Полная картина для регулятора, врача или инженера", 270, 560, "pu", 660, 80),
], edges=[E("dec", "c1"), E("dec", "c2"), E("dec", "c3"), E("c1", "t1"), E("c2", "t2"), E("c3", "t3"),
          E("t1", "out"), E("t2", "out"), E("t3", "out")])

# Fig 11-3: Autonomous Medical Cart pipeline.
D["ch11-medical-cart"] = dict(items=[
    N("i1", "Текст рецептов\nиз EHR", 0, 0, "p", 230, 90),
    N("i2", "Снимки\nштрихкодов", 270, 0, "p", 230, 90),
    N("i3", "Видео коридора\nс камер", 540, 0, "p", 230, 90),
    N("i4", "Телеметрия\nвесов", 810, 0, "p", 230, 90),
    N("s1", "1. Architecture\nбаза governance,\nпапки, аудит", 0, 260, "y", 230, 110),
    N("s2", "2. Ingestion\nlineage, проверка\nкачества", 270, 260, "p", 230, 110),
    N("s3", "3. Security\nPHI redaction,\nшифрование, RBAC", 540, 260, "r", 230, 110),
    N("s4", "4. Inference\nрецепт-штрихкод,\nнавигация, стабильность", 810, 260, "g", 230, 110),
    N("s5", "5. Responsible AI\nbias, объяснения,\nробастность", 1080, 260, "q", 230, 110),
    N("s6", "6. Reporting\nJSON и Markdown", 1350, 260, "pu", 230, 110),
    N("gov", "Governance DB: цепочка lineage-событий с хэшами, на каждом шаге", 0, 470, "n", 1580, 70),
], edges=[E("i1", "s2"), E("i2", "s2"), E("i3", "s2"), E("i4", "s2"),
          E("s1", "s2"), E("s2", "s3"), E("s3", "s4"), E("s4", "s5"), E("s5", "s6")])

# Own diagram: hash chain of lineage events with a revision event.
D["ch11-lineage-chain"] = dict(items=[
    N("e0", "Событие 0: ingestion\nprev = GENESIS\nhash = A", 0, 0, "p", 300, 120),
    N("e1", "Событие 1: security\nprev = A\nhash = B", 500, 0, "p", 300, 120),
    N("e2", "Событие 2: inference\nprev = B\nhash = C", 1000, 0, "p", 300, 120),
    N("rev", "Событие 3: исправление\nprev = C, revises = A\nисходное событие 0\nостаётся как есть", 0, 300, "y", 360, 140),
    T("Правка события 1 меняет его hash. Тогда prev события 2 больше не совпадает, и обман виден.", 0, 500, 18, "#868e96"),
], edges=[E("e0", "e1", "hash в prev"), E("e1", "e2", "hash в prev"), E("e2", "rev", "новое событие"),
          E("rev", "e0", "revises", dashed=True)])

if __name__ == "__main__":
    run_all(D)
