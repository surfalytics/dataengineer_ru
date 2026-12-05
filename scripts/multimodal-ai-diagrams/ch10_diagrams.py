#!/usr/bin/env python3
"""Data Engineering for Multimodal AI, chapter 10 (deployment and serving) diagrams.
Usage: python3 scripts/multimodal-ai-diagrams/ch10_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 10-2: canonical real-time inference pipeline (funnel). Main diagram.
D["ch10-inference-pipeline"] = dict(items=[
    N("s1", "Видео\n(камеры)", 0, 0, "p", 250, 90),
    N("s2", "Аудио\n(вибрация, речь)", 300, 0, "p", 250, 90),
    N("s3", "Текст сцены\n(OCR меток)", 600, 0, "p", 250, 90),
    N("s4", "Telemetry\n(температура, питание)", 900, 0, "p", 250, 90),
    N("al", "1. Ingestion и выравнивание: окна по 5 секунд на общей оси времени", 0, 160, "y", 1150, 80),
    N("pp", "2. Preprocessing: ресайз кадров, шумоподавление, нормализация (до 100 ms)", 0, 300, "y", 1150, 80),
    N("e1", "Encoder\nвидео", 0, 450, "g", 250, 90),
    N("e2", "Encoder\nаудио", 300, 450, "g", 250, 90),
    N("e3", "Encoder\nтекста", 600, 450, "g", 250, 90),
    N("e4", "Encoder\ntelemetry", 900, 450, "g", 250, 90),
    N("fu", "3. Fusion: temporal fusion transformer, cross-modal attention внутри окна", 0, 600, "q", 1150, 80),
    N("out", "4. Retrieval и ответ: ранжированные сегменты, timestamps, confidence (последние 50 ms)", 0, 740, "pu", 1150, 80),
    T("Воронка: широкие разнородные данные сверху, один вектор смысла внизу", 0, 860, 18, "#868e96"),
], edges=[E("s1", "al"), E("s2", "al"), E("s3", "al"), E("s4", "al"), E("al", "pp"),
          E("pp", "e1"), E("pp", "e2"), E("pp", "e3"), E("pp", "e4"),
          E("e1", "fu"), E("e2", "fu"), E("e3", "fu"), E("e4", "fu"), E("fu", "out")])

# Fig 10-3 and 10-4: multistage inference (data center query).
D["ch10-layered-inference"] = dict(items=[
    N("q", "Запрос оператора: вентилятор начал сбоить,\nлампа стала красной, шум выше порога?", 250, 0, "n", 700, 100),
    N("a1", "Стадия 1\nСущности: вентилятор, LED,\nаномальный звук", 0, 200, "p", 330, 120),
    N("a2", "Стадия 2\nПоследовательность во времени:\nзвук раньше лампы?", 400, 200, "p", 330, 120),
    N("a3", "Стадия 3\nПороги telemetry:\nпитание, RPM", 800, 200, "p", 330, 120),
    N("a4", "Стадия 4: fusion и решение. Все три условия выполнены в одном временном окне?", 0, 440, "q", 1130, 100),
    N("res", "Клип с подсветкой из инспекции робота (SLA 2 секунды)", 250, 640, "g", 700, 80),
], edges=[E("q", "a1"), E("a1", "a2"), E("a2", "a3"),
          E("a1", "a4"), E("a2", "a4"), E("a3", "a4"), E("a4", "res")])

# Fig 10-5: monitoring architecture.
D["ch10-monitoring"] = dict(items=[
    N("in", "Input logger\nсырые входы, timestamps,\nустройство", 0, 0, "p", 320, 120),
    N("pr", "Prediction logger\nраспределения ответов,\nlatency по modality", 400, 0, "p", 320, 120),
    N("fb", "Feedback collector\nправки, override,\nуспех задачи", 800, 0, "p", 320, 120),
    N("obs", "Observability stack: три потока вместе", 0, 220, "y", 1120, 80),
    N("rt", "Prometheus\nалерты в реальном времени", 100, 400, "g", 380, 100),
    N("wh", "Warehouse (BigQuery)\nретроспективный анализ", 640, 400, "g", 380, 100),
    N("dr", "Drift sensors, attribution, отбор образцов для переобучения", 100, 580, "q", 920, 80),
], edges=[E("in", "obs"), E("pr", "obs"), E("fb", "obs"), E("obs", "rt"), E("obs", "wh"),
          E("rt", "dr"), E("wh", "dr")])

# Fig 10-7: shadow evaluation and promotion.
D["ch10-shadow-promotion"] = dict(items=[
    N("tr", "Продуктовый трафик", 275, 0, "n", 350, 80),
    N("pm", "Production v2.3\nответы идут пользователям", 0, 180, "p", 380, 100),
    N("cm", "Кандидат v2.4 (shadow)\nответы не видит никто", 520, 180, "y", 380, 100),
    N("kpi", "Сравнение KPI: latency, точность,\nпринятие оператором", 200, 380, "q", 500, 100),
    N("up", "Выиграл по всем осям:\nпродвижение в production", 0, 600, "g", 380, 100),
    N("ke", "Проиграл:\nостаётся v2.3, кандидат на разбор", 520, 600, "r", 380, 100),
], edges=[E("tr", "pm"), E("tr", "cm"), E("pm", "kpi"), E("cm", "kpi"), E("kpi", "up"), E("kpi", "ke")])

# Fig 10-12: rollback decision graph.
D["ch10-rollback"] = dict(items=[
    N("mon", "Live serving и монитор метрик", 250, 0, "p", 400, 90),
    N("ok", "Метрики в пороге?", 250, 170, "q", 400, 160, shape="diamond"),
    N("go", "Продолжаем serve,\nдействий нет", 800, 205, "g", 300, 90),
    N("dr", "Сколько modalities\nдрейфует?", 250, 430, "q", 400, 160, shape="diamond"),
    N("one", "Одна:\nубрать её, serve\nв reduced-modality", 0, 700, "y", 360, 110),
    N("many", "Несколько:\nfull rollback на последний\nхороший manifest", 560, 700, "r", 360, 110),
    T("Graceful degradation: между «всё работает» и «всё упало» всегда есть промежуточный режим", 0, 850, 18, "#868e96"),
], edges=[E("mon", "ok"), E("ok", "go", "да"), E("ok", "dr", "нет"),
          E("dr", "one"), E("dr", "many")])

# Fig 10-13 and 10-14: session-oriented LBM serving with shallow and deep paths.
D["ch10-lbm-session"] = dict(items=[
    N("inp", "Новый multimodal вход\nв момент T", 0, 0, "p", 320, 100),
    N("cache", "Context cache:\nсостояние момента T-1", 0, 260, "n", 320, 100),
    N("lbm", "LBM inference:\nвход + контекст", 480, 130, "q", 320, 100),
    N("upd", "Обновлённый контекст\nдля момента T+1", 480, 360, "n", 320, 100),
    N("sh", "Shallow path: короткое окно,\nбыстрый alert оператору", 960, 0, "g", 360, 110),
    N("dp", "Deep path: длинная последовательность,\nасинхронно, выше confidence", 960, 260, "pu", 360, 110),
    N("an", "Аналитика, отчёты\nи цикл переобучения", 960, 480, "pu", 360, 90),
], edges=[E("inp", "lbm"), E("cache", "lbm"), E("lbm", "sh"), E("lbm", "dp"), E("lbm", "upd"),
          E("upd", "cache", dashed=True), E("dp", "an")])

if __name__ == "__main__":
    run_all(D)
