#!/usr/bin/env python3
"""Data Engineering for Multimodal AI, chapter 5 (feature engineering and feature store) diagrams.
Usage: python3 scripts/multimodal-ai-diagrams/ch05_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 5-2 / 5-4 / 5-10: modality-aware feature-engineering pipeline. Main diagram.
D["ch05-pipeline"] = dict(items=[
    N("raw", "Сырые данные:\nтекст, картинки, звук,\nвидео, lidar", 0, 0, "p", 270, 110),
    N("pre", "Preprocessing по modality:\nresize, нормализация,\nресемплинг, метки времени", 340, 0, "p", 290, 110),
    N("enc", "Encoders\n(предобученные модели)\nпо одному на modality", 700, 0, "y", 270, 110),
    N("emb", "Embeddings\nв общем пространстве:\ntensor + время", 1040, 0, "y", 270, 110),
    N("fus", "Fusion:\nобъединение признаков\nразных modalities", 1380, 0, "g", 270, 110),
    N("store", "Feature store и индекс:\nверсии, lineage,\nonline и offline", 1380, 220, "g", 270, 110),
    N("mod", "Модели:\nобучение и inference", 1040, 220, "pu", 270, 110),
    T("Этапы 1-3: feature engineering. Этап 4: fusion. Этап 5: хранение и индексация.", 0, 220, 18, "#868e96"),
], edges=[E("raw", "pre"), E("pre", "enc"), E("enc", "emb"), E("emb", "fus"),
          E("fus", "store"), E("store", "mod")])

# Fig 5-5 .. 5-9: old early/late/hybrid vs five fusion architectures, with the data engineer's job under each.
D["ch05-fusion-five"] = dict(items=[
    T("До 2020: early fusion (склейка сырых признаков), late fusion (объединение выходов), hybrid. Сегодня пять семейств:", 0, -60, 20, "#1971c2"),
    N("a1", "Encoder-decoder\nencoders → общее\nпространство → decoder\n(lidar + radar → карта сцены)", 0, 0, "y", 290, 150),
    N("a2", "Attention-based\nмодель учит веса\nвнутри и между modalities\n(в темноте больше lidar)", 320, 0, "y", 290, 150),
    N("a3", "Graph-based\nузлы: пешеходы, машины;\nрёбра: связи; GNN\nпередаёт информацию", 640, 0, "y", 290, 150),
    N("a4", "Generative\nвосстановление\nпропавших признаков\n(VAE, диффузия)", 960, 0, "y", 290, 150),
    N("a5", "Constraint-based\ncontrastive loss:\nсвязанные пары рядом\nв пространстве embedding", 1280, 0, "y", 290, 150),
    N("d1", "Data engineer:\nвыровненные по времени\nembeddings, батчи,\nнормализация, padding", 0, 260, "g", 290, 150),
    N("d2", "Data engineer:\nсинхронные метки, длины\nпоследовательностей,\nлоги attention", 320, 260, "g", 290, 150),
    N("d3", "Data engineer:\nстроит граф, версии схем,\nупрощение ради latency,\nлоги предсказаний", 640, 260, "g", 290, 150),
    N("d4", "Data engineer:\nвыровненные входы,\nмониторинг откатов,\nпроверка синтетики", 960, 260, "g", 290, 150),
    N("d5", "Data engineer:\nпары-кандидаты для\nобучения, хранилища\nembeddings с версиями", 1280, 260, "g", 290, 150),
], edges=[E("a1", "d1"), E("a2", "d2"), E("a3", "d3"), E("a4", "d4"), E("a5", "d5")])

# Fig 5-11 .. 5-15: four feature store patterns, each adds what the previous one lacked.
D["ch05-store-patterns"] = dict(items=[
    N("p1", "1. Dual-layer\noffline store для обучения\n+ online store для inference", 0, 0, "p", 310, 130),
    N("p2", "2. Vector-augmented hybrid\n+ векторная база с ANN-поиском\nрядом со структурным хранилищем", 400, 0, "p", 310, 130),
    N("p3", "3. Metadata-governed feature mesh\nхранилища по modality\n+ центральный реестр, контракты", 800, 0, "p", 310, 130),
    N("p4", "4. Graph-integrated\n+ knowledge graph:\nпризнаки связаны с понятиями", 1200, 0, "p", 310, 130),
    N("w1", "Не хватает:\nпоиска по смыслу", 0, 230, "y", 310, 100),
    N("w2", "Не хватает: управления\nи переиспользования признаков", 400, 230, "y", 310, 100),
    N("w3", "Не хватает:\nрассуждений о связях", 800, 230, "y", 310, 100),
    N("w4", "Нужен для регуляторики,\nсемантического поиска, планирования", 1200, 230, "g", 310, 100),
], edges=[E("p1", "p2"), E("p2", "p3"), E("p3", "p4"),
          E("p1", "w1"), E("p2", "w2"), E("p3", "w3"), E("p4", "w4")])

# Fig 5-12: dual-layer pattern.
D["ch05-dual-layer"] = dict(items=[
    N("batch", "Batch pipelines\n(история, ночные задачи)", 0, 0, "p", 290, 100),
    N("stream", "Stream pipelines\n(события в реальном времени)", 0, 200, "p", 290, 100),
    N("tr", "Преобразования по modality\nодни определения признаков,\nверсии в Feast или Tecton", 400, 100, "y", 330, 110),
    N("off", "Offline store\nBigQuery, Delta Lake\nпартиции по времени", 850, 0, "g", 290, 110),
    N("on", "Online store\nBigTable, key-value\nключ: entity ID + время", 850, 200, "g", 290, 110),
    N("train", "Обучение\nи эксперименты", 1260, 0, "pu", 250, 110),
    N("inf", "Inference\nс малой latency", 1260, 200, "pu", 250, 110),
], edges=[E("batch", "tr"), E("stream", "tr"), E("tr", "off"), E("tr", "on"),
          E("off", "train"), E("on", "inf")])

# Fig 5-18: production feature store layout for the Waymo playbook.
D["ch05-production-store"] = dict(items=[
    N("moti", "Waymo Motion TFRecords\nтраектории агентов", 0, 0, "p", 290, 110),
    N("reas", "WOMD Reasoning JSON\nвопросы и ответы\nо поведении агентов", 0, 220, "p", 290, 110),
    N("mf", "Признаки движения:\nскорость, курс,\nускорение", 380, 0, "y", 270, 110),
    N("tf", "Sentence-BERT:\nembedding текста\n768 чисел", 380, 220, "y", 270, 110),
    N("al", "Выравнивание\nпо scenario_id:\nодин срез реальности", 740, 110, "y", 270, 110),
    N("ef", "Early fusion:\nсклейка векторов\nдвижения и текста", 1100, 110, "g", 270, 110),
    N("fs", "Vertex AI Feature Store\nagent_id, timestamp,\nисточник modality", 1100, 330, "g", 270, 110),
    N("use", "Потребители:\nintent prediction,\nпоиск, ranking", 740, 330, "pu", 270, 110),
], edges=[E("moti", "mf"), E("reas", "tf"), E("mf", "al"), E("tf", "al"), E("al", "ef"),
          E("ef", "fs"), E("fs", "use")])

if __name__ == "__main__":
    run_all(D)
