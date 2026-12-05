#!/usr/bin/env python3
"""Data Engineering for Multimodal AI, chapter 9 (cloud-native scaling) diagrams.
Usage: python3 scripts/multimodal-ai-diagrams/ch09_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Fig 9-1, 9-2, 9-8: execution fabric and layered model. Main diagram.
D["ch09-execution-fabric"] = dict(items=[
    Z("Kubernetes: autoscaling, изоляция ресурсов, жизненный цикл pod", -30, 160, 1290, 640),
    N("s1", "Снимки DICOM\n(пакеты в облачное хранилище)", 0, 0, "p", 290, 90),
    N("s2", "Телеметрия ICU\n(поток через pub/sub)", 320, 0, "p", 290, 90),
    N("s3", "Лаборатория и заметки\nиз EHR", 640, 0, "p", 290, 90),
    N("s4", "Эпидемиология\n(API агентств)", 960, 0, "p", 290, 90),
    N("beam", "Слой 1. Потоковый движок: Beam на Dataflow\nвыравнивает modality по времени и patient ID, окна и watermark", 0, 220, "y", 1250, 100),
    N("spark", "Слой 2. Batch: Spark на Kubernetes\nпризнаки: GPU-пул для снимков, CPU-пул для заметок и labs, SQL и broadcast", 0, 410, "y", 1250, 100),
    N("ray", "Слой 3. AI runtime: Ray + KubeRay\nRay Data, Ray Train, Ray Serve с vLLM: обучение и serving в одном месте", 0, 600, "g", 1250, 100),
    N("doc", "Врач задаёт вопрос на естественном языке и получает ответ за миллисекунды", 0, 850, "pu", 1250, 80),
], edges=[E("s1", "beam"), E("s2", "beam"), E("s3", "beam"), E("s4", "beam"),
          E("beam", "spark", "patient-events в хранилище"), E("spark", "ray", "embeddings в Parquet"),
          E("ray", "doc")])

# Fig 9-3: modality alignment with Beam.
D["ch09-beam-alignment"] = dict(items=[
    N("icu", "ICU telemetry\nприходит каждую долю секунды\nразбор и обогащение на лету", 0, 0, "p", 360, 120),
    N("scan", "Снимки DICOM\nпакеты раз в день или неделю\nдекодирование срезов", 420, 0, "p", 360, 120),
    N("lab", "Лабораторные результаты\nнормализация по\nреференсным диапазонам", 840, 0, "p", 360, 120),
    N("align", "Выравнивание по времени в Beam:\nокна, watermark, ключ patient ID + timestamp", 150, 250, "y", 900, 110),
    N("fused", "Одна слитая запись patient-event\nбез временного рассогласования", 300, 470, "g", 600, 100),
    N("c1", "Spark", 150, 680, "pu", 260, 70),
    N("c2", "Ray", 470, 680, "pu", 260, 70),
    N("c3", "Хранилище BigQuery", 790, 680, "pu", 260, 70),
], edges=[E("icu", "align"), E("scan", "align"), E("lab", "align"), E("align", "fused"),
          E("fused", "c1"), E("fused", "c2"), E("fused", "c3")])

# Fig 9-5: Ray on Kubernetes, training and serving.
D["ch09-ray-train-serve"] = dict(items=[
    N("src", "Выход Spark: embeddings в Parquet\n(снимки, vitals, labs, заметки, эпидемиология)", 150, 0, "p", 560, 100),
    N("data", "Ray Data: шардирует embeddings\nпо CPU и GPU, готовит батчи", 150, 190, "y", 560, 100),
    N("train", "Ray Train: распределённое обучение\nvision-language transformer\n(DDP или FSDP)", 0, 390, "g", 400, 120),
    N("serve", "Ray Serve + vLLM\npaged attention,\ncontinuous batching", 520, 390, "g", 340, 120),
    N("ckpt", "Checkpoint store\nв облачном хранилище", 0, 620, "y", 400, 90),
    N("q", "Запрос врача:\n«какой приоритет triage?»", 950, 405, "pu", 280, 90),
], edges=[E("src", "data"), E("data", "train"), E("data", "serve"), E("train", "ckpt"),
          E("ckpt", "serve", "новая версия модели"), E("q", "serve")])

# Fig 9-7: three kinds of DAG.
D["ch09-dag-kinds"] = dict(items=[
    N("h1", "Потоковый движок (Beam)", 0, 0, "p", 380, 80),
    N("h2", "Batch-фреймворк (Spark)", 440, 0, "p", 380, 80),
    N("h3", "AI runtime (Ray)", 880, 0, "p", 380, 80),
    N("d1", "DAG явный:\nвы сами описываете операторы\nи связи, runner следит\nза event time", 0, 170, "y", 380, 130),
    N("d2", "DAG компилируется:\nвы пишете DataFrame,\nоптимизатор строит план\nи раздаёт по executors", 440, 170, "y", 380, 130),
    N("d3", "DAG динамический:\nрождается во время работы из\nфункций и actors; аннотации\nресурсов решают CPU или GPU", 880, 170, "y", 380, 130),
    N("f1", "Подходит для приёма\nи выравнивания по времени", 0, 390, "g", 380, 90),
    N("f2", "Подходит для SQL\nи пакетных признаков", 440, 390, "g", 380, 90),
    N("f3", "Подходит для обучения,\nserving и оркестрации", 880, 390, "g", 380, 90),
    T("Ни один подход не лучший: надо понять, какой DAG подходит какой стадии, и чисто сделать передачи между ними.", 0, 520, 18, "#868e96"),
], edges=[E("h1", "d1"), E("h2", "d2"), E("h3", "d3"), E("d1", "f1"), E("d2", "f2"), E("d3", "f3")])

# Fig 9-9..9-13: scaling profile per modality.
D["ch09-scaling-signals"] = dict(items=[
    T("Modality", 0, -50, 20, "#1971c2"), T("Сигнал масштабирования", 440, -50, 20, "#1971c2"), T("Что делает автоскейлер", 900, -50, 20, "#1971c2"),
    N("m1", "Радиология\nпакеты DICOM, GPU", 0, 0, "p", 330, 90),
    N("s1", "GPU memory,\nразмер батча", 440, 0, "y", 330, 90),
    N("a1", "Прогрев GPU заранее,\nпосле работы узлы до нуля", 900, 0, "g", 360, 90),
    N("m2", "Телеметрия ICU\nпоток, мало CPU", 0, 170, "p", 330, 90),
    N("s2", "Event rate,\nотставание watermark", 440, 170, "y", 330, 90),
    N("a2", "Больше stateless workers\nна Dataflow", 900, 170, "g", 360, 90),
    N("m3", "Заметки врачей\nвсплески, много памяти", 0, 340, "p", 330, 90),
    N("s3", "Concurrency,\nдавление на память", 440, 340, "y", 330, 90),
    N("a3", "2 заметки на контейнер,\nочередь, прогноз по обходам", 900, 340, "g", 360, 90),
    N("m4", "Generative inference\nвсплески, важна задержка", 0, 510, "p", 330, 90),
    N("s4", "Глубина очереди,\ntail latency p95", 440, 510, "y", 330, 90),
    N("a4", "Новые реплики, если p95 > 200 ms\n(в пределах квоты GPU)", 900, 510, "g", 360, 90),
], edges=[E("m1", "s1"), E("s1", "a1"), E("m2", "s2"), E("s2", "a2"),
          E("m3", "s3"), E("s3", "a3"), E("m4", "s4"), E("s4", "a4")])

# Own diagram for the cross-modal dependency section.
D["ch09-readiness-gates"] = dict(items=[
    T("1. Stream и batch", 0, -45, 20, "#1971c2"),
    N("a1", "Stream пишет окно\nв хранилище", 0, 0, "p", 320, 90),
    N("a2", "Рядом кладёт маркер\nend-of-window", 420, 0, "y", 320, 90),
    N("a3", "Batch читает окно,\nтолько если есть маркер", 840, 0, "g", 360, 90),
    T("2. Обучение и serving", 0, 155, 20, "#1971c2"),
    N("b1", "Эпоха готова:\ncheckpoint в хранилище", 0, 200, "p", 320, 90),
    N("b2", "Сообщение pub/sub:\nmodel ID, checkpoint URI,\nschema hash", 420, 200, "y", 320, 90),
    N("b3", "Serving: проверка, новые реплики,\nhealth check, cutover без простоя", 840, 200, "g", 360, 90),
    T("3. Запрос к модели", 0, 355, 20, "#1971c2"),
    N("c1", "Запрос врача\nс несколькими modality", 0, 410, "p", 320, 90),
    N("c2", "Modal contract validator:\nвсе нужные modality есть?", 420, 390, "q", 320, 130, shape="diamond"),
    N("c3", "Да: запрос идёт\nв inference engine", 840, 380, "g", 360, 80),
    N("c4", "Нет по таймауту: ответ\n«не хватает данных»", 840, 520, "r", 360, 80),
], edges=[E("a1", "a2"), E("a2", "a3"), E("b1", "b2"), E("b2", "b3"),
          E("c1", "c2"), E("c2", "c3", "да"), E("c2", "c4", "нет")])

# Fig 9-14: reserved vs preemptible training.
D["ch09-preemptible-training"] = dict(items=[
    N("crit", "Критическая линия: reserved GPU\nmultimodal fusion heads, joint encoders,\nранние эпохи. Прерывать нельзя", 0, 0, "r", 470, 130),
    N("opp", "Оппортунистическая линия: preemptible GPU\nадаптеры, auxiliary heads, continual learning.\nЧасто пишут checkpoint, можно перезапускать", 570, 0, "g", 520, 130),
    N("ckpt", "Общий checkpoint store", 330, 250, "y", 430, 80),
    N("bb", "Backbone забирает артефакты\nоппортунистических задач в своём темпе", 280, 420, "pu", 530, 90),
    N("rt", "Если preemptible узел забрали: lineage-планировщик\nраздаёт shards живым workers и\nвосстанавливает прогресс из checkpoint", 570, 620, "q", 520, 110),
], edges=[E("crit", "ckpt"), E("opp", "ckpt"), E("ckpt", "bb"), E("opp", "rt", "сбой узла", dashed=True)])

# Fig 9-15, 9-16: shard dispatch and shard-aware scheduling.
D["ch09-shard-dispatch"] = dict(items=[
    T("Memory-tiered sharding: классификация до отправки", 0, -50, 20, "#1971c2"),
    N("in", "Входящие shards", 0, 0, "p", 330, 80),
    N("cls", "Классификатор: modality, размер тензора,\nцена decode, объём памяти", 420, 0, "y", 450, 80),
    N("h", "Heavy: DICOM tiles, CNN\n-> GPU с большой памятью", 0, 190, "r", 400, 90),
    N("m", "Medium: imaging + таблицы, FFT\n-> смешанные GPU/CPU узлы", 440, 190, "y", 400, 90),
    N("l", "Light: labs, vitals, текст\n-> только CPU", 880, 190, "g", 380, 90),
    T("Shard-aware scheduling: подготовка памяти до запуска", 0, 360, 20, "#1971c2"),
    N("p1", "1. Разобрать\nmodality запроса", 0, 410, "p", 230, 90),
    N("p2", "2. Посчитать\nmemory signature hash", 280, 410, "p", 230, 90),
    N("p3", "3. Сгруппировать\nпохожие footprint", 560, 410, "y", 230, 90),
    N("p4", "4. Заранее выделить\nи закрепить буферы", 840, 410, "y", 230, 90),
    N("p5", "5. Dispatch\nв inference engine", 1120, 410, "g", 230, 90),
], edges=[E("in", "cls"), E("cls", "h"), E("cls", "m"), E("cls", "l"),
          E("p1", "p2"), E("p2", "p3"), E("p3", "p4"), E("p4", "p5")])

# Fig 9-17: shuffle join vs broadcast join.
D["ch09-broadcast-join"] = dict(items=[
    T("Shuffle join", 0, -50, 22, "#c92a2a"), T("Broadcast join", 640, -50, 22, "#2f9e44"),
    N("l1", "Executor A\nкусок patient-events (ГБ)", 0, 0, "p", 400, 90),
    N("l2", "Executor B\nкусок patient-events (ГБ)", 0, 230, "p", 400, 90),
    N("l3", "Каждый join: сериализация,\nпередача по сети,\nдесериализация", 0, 440, "r", 400, 110),
    N("r0", "Малая таблица lookup\n(пороги доз, коды labs: МБ)", 700, 0, "y", 400, 90),
    N("r1", "Executor A\njoin локально", 560, 230, "g", 280, 90),
    N("r2", "Executor B\njoin локально", 960, 230, "g", 280, 90),
    N("r3", "Сети во время join нет\n(в книге: время Spark меньше на 30%+)", 640, 440, "g", 520, 110),
], edges=[E("l1", "l2", "обмен по ключу"), E("l2", "l3"),
          E("r0", "r1", "копия"), E("r0", "r2", "копия"), E("r1", "r3"), E("r2", "r3")])

# Playbook: predictive autoscaler loop.
D["ch09-predictive-loop"] = dict(items=[
    N("s1", "1. Собрать сигналы:\nPACS, смены, ED census,\nчисло пациентов в ICU", 0, 0, "p", 290, 110),
    N("s2", "2. Разобрать\nисторические паттерны", 340, 0, "p", 290, 110),
    N("s3", "3. Прогнозы:\nправила + LLM", 680, 0, "y", 290, 110),
    N("s4", "4. Оценка\nуверенности", 1020, 0, "y", 290, 110),
    N("dec", "should_prewarm:\nуверенность > 60%,\nдо события 2-15 минут,\nGPU или > 100 пациентов", 940, 220, "q", 460, 240, shape="diamond"),
    N("act", "5. Prewarming:\nGPU, framework, веса,\nпрогрев CUDA", 500, 290, "g", 290, 110),
    N("no", "Ничего не делаем:\nне платим за лишний прогрев", 980, 570, "r", 380, 90),
], edges=[E("s1", "s2"), E("s2", "s3"), E("s3", "s4"), E("s4", "dec"), E("dec", "act", "да"),
          E("dec", "no", "нет"), E("act", "s1", "цикл каждые 5 минут", dashed=True)])

if __name__ == "__main__":
    run_all(D)
