#!/usr/bin/env python3
"""Chapter 13 (AI and ML) diagrams. Usage: ch13_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- Figure 13.1: three layers of AWS ML and AI ----------
D["ch13-ml-ai-stack"] = dict(items=[
    Z("Уровень 1. AI-сервисы: готовые модели и простой API", -20, -50, 1100, 170),
    N("a1", "Translate", 0, 0, "g", 190, 80), N("a2", "Transcribe", 210, 0, "g", 190, 80),
    N("a3", "Textract", 420, 0, "g", 190, 80), N("a4", "Comprehend", 630, 0, "g", 190, 80),
    N("a5", "Rekognition", 840, 0, "g", 190, 80),
    Z("Уровень 2. ML-сервисы: свои модели без управления серверами", -20, 150, 1100, 170),
    N("m1", "Amazon SageMaker:\nподготовка, обучение, развёртывание", 0, 200, "p", 500, 80),
    N("m2", "SageMaker JumpStart,\nAmazon Bedrock (generative AI)", 530, 200, "p", 500, 80),
    Z("Уровень 3. Фреймворки и инфраструктура: для экспертов ML", -20, 350, 1100, 170),
    N("f1", "Deep Learning AMI", 0, 400, "y", 320, 80),
    N("f2", "Deep Learning Containers", 350, 400, "y", 320, 80),
    N("f3", "Фреймворки глубокого\nобучения (предустановлены)", 700, 400, "y", 330, 80),
], edges=[])

# ---------- SageMaker phases (our scheme from the text) ----------
D["ch13-sagemaker-phases"] = dict(items=[
    Z("1. Подготовка", -20, -40, 260, 420), Z("2. Построение", 280, -40, 260, 420),
    Z("3. Обучение и настройка", 580, -40, 260, 420), Z("4. Развёртывание", 880, -40, 260, 420),
    N("a1", "Ground Truth:\nразметка данных", 0, 20, "p", 220, 90),
    N("a2", "Data Wrangler:\nподготовка без кода", 0, 150, "p", 220, 90),
    N("a3", "Clarify:\nпоиск смещения", 0, 280, "p", 220, 90),
    N("b1", "Studio notebooks", 300, 20, "g", 220, 90),
    N("b2", "Autopilot:\nмодель из таблицы", 300, 150, "g", 220, 90),
    N("b3", "JumpStart:\nготовые решения", 300, 280, "g", 220, 90),
    N("c1", "Training job:\nкластер на время обучения", 600, 20, "y", 220, 90),
    N("c2", "Hyperparameter\ntuning", 600, 150, "y", 220, 90),
    N("c3", "Experiments:\nжурнал запусков", 600, 280, "y", 220, 90),
    N("d1", "Batch transform:\nпредсказания для набора", 900, 20, "pu", 220, 90),
    N("d2", "Endpoint:\nпредсказания сразу", 900, 150, "pu", 220, 90),
    N("d3", "Model Monitor:\nследит за качеством", 900, 280, "pu", 220, 90),
], edges=[E("a2", "b2"), E("b2", "c2"), E("c2", "d2")])

# ---------- AI services turn unstructured data into metadata ----------
D["ch13-ai-services-pipeline"] = dict(items=[
    N("s1", "Аудио:\nзвонки, встречи", 0, 0, "p", 200, 90),
    N("s2", "PDF, сканы,\nформы", 0, 140, "p", 200, 90),
    N("s3", "Фото и видео", 0, 280, "p", 200, 90),
    N("v1", "Transcribe", 280, 0, "g", 200, 90),
    N("v2", "Textract", 280, 140, "g", 200, 90),
    N("v3", "Rekognition", 280, 280, "g", 200, 90),
    N("r1", "Текст расшифровки", 560, 0, "y", 220, 90),
    N("r2", "Текст и CSV\nиз документа", 560, 140, "y", 220, 90),
    N("r3", "Метки объектов\nс временем и уверенностью", 560, 280, "y", 220, 90),
    N("c", "Comprehend:\nтональность, сущности,\nPII", 860, 70, "g", 220, 100),
    N("t", "Результаты:\nS3, DynamoDB, Redshift", 1140, 140, "pu", 240, 90),
], edges=[E("s1", "v1"), E("s2", "v2"), E("s3", "v3"),
          E("v1", "r1"), E("v2", "r2"), E("v3", "r3"),
          E("r1", "c"), E("r2", "c"), E("c", "t"), E("r3", "t")])

# ---------- Hands-on: SQS -> Lambda -> Comprehend ----------
D["ch13-comprehend-flow"] = dict(items=[
    N("w", "Сайт:\nновый отзыв", 0, 0, "p", 200, 90),
    N("q", "Очередь SQS", 260, 0, "y", 200, 90),
    N("l", "Lambda:\nанализ отзыва", 520, 0, "g", 200, 90),
    N("c", "Comprehend:\ntональность и сущности", 780, 0, "g", 240, 90),
    N("g", "CloudWatch Logs:\nрезультат анализа", 520, 170, "q", 200, 90),
    Z("В production: Step Functions", 740, 150, 560, 380),
    N("sf", "Step Functions:\nветка по тональности", 800, 200, "pu", 240, 90),
    N("n", "NEGATIVE:\nслужба поддержки", 760, 380, "r", 240, 90),
    N("x", "MIXED:\nменеджер", 1040, 380, "y", 220, 90),
], edges=[E("w", "q"), E("q", "l"), E("l", "c"), E("l", "g"),
          E("l", "sf", dashed=True), E("sf", "n"), E("sf", "x")])

if __name__ == "__main__":
    run_all(D)
