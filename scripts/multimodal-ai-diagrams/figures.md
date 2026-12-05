# Figures

| Глава | Figure | Идея | Наш файл | Статус |
|---|---|---|---|---|
| 0 | — | Карта книги (наша схема для обзора) | ch00-book-map.png | redrawn (own diagram) |
| 1 | 1-1 | Архитектура semantic layer Granite | ch01-semantic-layer.png | redrawn (spec written) |
| 1 | 1-2 | Минимальный multimodal data contract | ch01-data-contract.png | redrawn (spec written) |
| 1 | 1-3 | Четыре cloud-native принципа | — | skipped: таблица в тексте |
| 1 | 1-4 | Шесть слоёв Granite | ch01-granite-layers.png | redrawn (spec written) |
| 1 | 1-5 | Девять стадий жизненного цикла | ch01-lifecycle.png | redrawn (spec written) |
| 1 | 1-6..1-12 | Стадии 1-9 на примере Granite | — | skipped: показаны в таблице стадий и на схеме 1-5 |
| 1 | 1-13 | Карта playbook и концепций | — | skipped: пересказана текстом |
| 1 | 1-14, 1-15 | Скриншоты интерфейса рецензента | — | skipped: скриншоты |
| 2 | 2-1 | Архитектура vector-native storage | ch02-embedding-retrieval.png | redrawn: объединена с 2-4 |
| 2 | 2-2 | Три стратегии ANN: HNSW, IVF, DiskANN | ch02-ann-strategies.png | redrawn (spec written) |
| 2 | 2-3 | Composable lakehouse | ch02-lakehouse.png | redrawn (spec written) |
| 2 | 2-4 | Embedding и retrieval StreamBuy | ch02-embedding-retrieval.png | redrawn (spec written) |
| 2 | 2-5 | Контейнерный стек StreamBuy | ch02-container-stack.png | redrawn (spec written) |
| 2 | 2-6 | Live-событие: node pools, autoscaling | — | skipped: слои описаны текстом и схемой 2-8 |
| 2 | 2-7 | Streaming ingestion | ch02-streaming-ingestion.png | redrawn (spec written) |
| 2 | 2-8 | Четыре стратегии scaling | ch02-scaling.png | redrawn (spec written) |
| 2 | 2-9 | Стек observability | ch02-observability.png | redrawn (spec written) |
| 2 | 2-10 | Data fabric StreamBuy | — | skipped: слои пересказаны текстом, сравнение в таблице |
| 2 | 2-11 | Data mesh StreamBuy | ch02-data-mesh.png | redrawn (spec written) |
| 3 | 3-1 | Онбординг Revault: пять каналов сходятся в общий контекст | ch03-onboarding-context.png | redrawn (spec written) |
| 3 | 3-2, 3-3 | Управляемая платформа и составная архитектура | ch03-archetypes.png | redrawn (spec written): два рисунка в одном |
| 3 | 3-4 | Потоковая инфраструктура: журнал, процессор, hot/cold | ch03-streaming.png | redrawn (spec written) |
| 3 | 3-5 | Слой представления: сырые артефакты в типизированные объекты | — | skipped: показан кодом ch03_representation.py и списком в тексте |
| 3 | 3-6 | Временная сборка состояния | ch03-temporal-state.png | redrawn (spec written) |
| 3 | 3-7 | Выборочное получение контекста, decision bundle | ch03-decision-bundle.png | redrawn (spec written) |
| 3 | 3-8 | Четыре этапа playbook | — | skipped: пересказан нумерованным списком |
| 4 | 4-1 | Эталонный pipeline приёма | ch04-reference-pipeline.png | redrawn (spec written) |
| 4 | 4-2 | Traditional ETL pipeline | ch04-modernization.png | redrawn (spec written): левая колонка |
| 4 | 4-3 | Путь модернизации | ch04-modernization.png | redrawn (spec written) |
| 4 | 4-4 | Hybrid AI приём | ch04-modernization.png | redrawn (spec written): правая колонка |
| 4 | 4-5 | Agentic pipeline, замкнутый цикл | ch04-agentic-loop.png | redrawn (spec written) |
| 4 | 4-6 | Agentic pipeline ByteEats | — | skipped: агенты перечислены в тексте |
| 4 | 4-7 | Дерево ETL или ELT | ch04-elt-decision.png | redrawn (spec written) |
| 4 | 4-8 | Архитектура данных ByteEats | — | skipped: шесть решений описаны в тексте |
| 4 | 4-9 | Эволюция схемы в ELT | ch04-schema-evolution.png | redrawn (spec written) |
| 4 | 4-10 | Dead letter architecture | ch04-dlq.png | redrawn (spec written) |
| 4 | 4-11 | Integrity и annotation для ByteEats | ch04-integrity-annotation.png | redrawn (spec written) |
| 4 | 4-12 | Сквозной поток playbook | ch04-build-flow.png | redrawn (spec written) |
| 5 | 5-1 | Иерархия tensors (rank 1-5) | — | skipped: таблица rank в тексте |
| 5 | 5-2, 5-4, 5-10 | Pipeline признаков с учётом modality (три акцента) | ch05-pipeline.png | redrawn (spec written) |
| 5 | 5-3 | Извлечение признаков по modality в BayGo | — | skipped: таблица в тексте |
| 5 | 5-5 | Fusion до 2024 и после | ch05-fusion-five.png | redrawn (spec written) |
| 5 | 5-6, 5-7, 5-8, 5-9 | Encoder-decoder, attention, graph, generative fusion BayGo | ch05-fusion-five.png | redrawn: одна сводная схема пяти архитектур, детали в тексте |
| 5 | 5-11 | Обзор четырёх паттернов feature store | ch05-store-patterns.png | redrawn (spec written) |
| 5 | 5-12 | Dual-layer pattern | ch05-dual-layer.png | redrawn (spec written) |
| 5 | 5-13, 5-14, 5-15 | Vector-augmented, feature mesh, graph-integrated | ch05-store-patterns.png | redrawn: в сводной схеме паттернов, детали в тексте |
| 5 | 5-16, 5-17 | Два pipeline BayGo: западный флот и исследователи | — | skipped: описаны в тексте |
| 5 | 5-18 | Production feature store для playbook Waymo | ch05-production-store.png | redrawn (spec written) |
| 6 | 6-1 | Четыре слоя архитектуры TelMo | ch06-telmo-layers.png | redrawn (spec written) |
| 6 | 6-2, 6-3 | Цикл векторного поиска и сценарий с жалобой | ch06-vector-loop.png | redrawn (spec written, две схемы в одной) |
| 6 | 6-4, 6-5 | Обход графа на несколько шагов, подграф | ch06-graph-traversal.png | redrawn (spec written, две схемы в одной) |
| 6 | 6-6, 6-7 | Гибридное хранение и поиск, сценарий | ch06-hybrid-retrieval.png | redrawn (spec written, две схемы в одной) |
| 6 | 6-8, 6-11 | Три зоны кэша, полевой сценарий | ch06-cache-tiers.png | redrawn (spec written, сценарий описан списком) |
| 6 | 6-9, 6-10 | Статический и динамический кэш | — | skipped: разобраны текстом и таблицей 6-1 |
| 6 | 6-12 | Общая схема playbook (два pipeline, граф, Redis, Streamlit) | — | skipped: описана списком шагов |
| 6 | 6-13 - 6-18 | Скриншоты Neo4j и Streamlit | — | skipped: скриншоты, идей не добавляют |
| 7 | 7-1 | Lambda и kappa | ch07-lambda-kappa.png | redrawn (spec written) |
| 7 | 7-2, 7-3, 7-7 | Event-driven pipeline FieldSense | ch07-fieldsense-pipeline.png | redrawn (spec written) |
| 7 | 7-4, 7-5 | Preprocessing и fusion | — | skipped: показаны в схеме 7-2/7-3 и в тексте |
| 7 | 7-6, 7-30, 7-31 | Дерево решений inference router | ch07-router-tree.png | redrawn (spec written) |
| 7 | 7-8..7-14 | Графики input, cross-modal, latency и semantic drift | — | skipped: графики с данными, числа книги даны в тексте и в коде |
| 7 | 7-15, 7-16, 7-17 | Четыре слоя мониторинга | ch07-layered-monitoring.png | redrawn (spec written) |
| 7 | 7-18, 7-19 | Безопасное переобучение | — | skipped: тот же цикл, что ch08-retraining.png в главе 8 |
| 7 | 7-20, 7-21, 7-22, 7-23 | Разделение edge и cloud | ch07-edge-cloud.png | redrawn (spec written) |
| 7 | 7-24, 7-25, 7-26 | Federated learning | ch07-federated.png | redrawn (spec written) |
| 7 | 7-27 | Preprocessing в проде | — | skipped: повторяет 7-4 |
| 7 | 7-28, 7-29 | Окно fusion plus-minus 500 мс | ch07-fusion-window.png | redrawn (spec written) |
| 8 | 8-1 | Жизненный цикл MLOps ForgeSense | ch08-lifecycle.png | redrawn (spec written) |
| 8 | 8-2 | CI/CD pipeline | ch08-cicd.png | redrawn (spec written) |
| 8 | 8-3 | Граф lineage: версии данных и эксперимент | ch08-lineage.png | redrawn (spec written) |
| 8 | 8-4 | Автоматическое переобучение | ch08-retraining.png | redrawn (spec written) |
| 8 | 8-5 | Temporal alignment | ch08-alignment.png | redrawn (spec written) |
| 8 | 8-6 | Feature store: два хранилища | ch08-feature-store.png | redrawn (spec written) |
| 8 | 8-7 | Шесть слоёв validation | ch08-validation.png | redrawn (spec written) |
| 8 | 8-8 | Стек observability | ch08-observability.png | redrawn (spec written) |
| 8 | 8-9..8-11 | Скриншоты dashboard (статистика, drift, метрики) | — | skipped: скриншоты, ничего не добавляют к тексту |
| 8 | 8-12 | DAG playbook | ch08-dag.png | redrawn (spec written) |
| 8 | 8-13 | Feature store как память | — | skipped: та же идея, что на 8-6, описана в тексте |
| 9 | Figure 9-1, 9-2, 9-8 | Три слоя: Kubernetes, Beam и Spark, Ray; полная эталонная архитектура | ch09-execution-fabric.png | redrawn (три рисунка в одном) |
| 9 | Figure 9-3 | Выравнивание modality в Beam | ch09-beam-alignment.png | redrawn |
| 9 | Figure 9-4 | Spark на Kubernetes | — | skipped: идея в тексте и на ch09-execution-fabric.png (GPU и CPU пулы) |
| 9 | Figure 9-5 | Ray: обучение и serving | ch09-ray-train-serve.png | redrawn |
| 9 | Figure 9-6 | Data loader между хранилищем и обучением | — | skipped: простая схема, хватает текста |
| 9 | Figure 9-7 | Три вида DAG | ch09-dag-kinds.png | redrawn |
| 9 | Figure 9-9 | График нагрузки по modality за день | — | skipped: график без чисел; вместо него таблица профилей |
| 9 | Figures 9-10..9-13 | Сигналы автомасштабирования радиологии, телеметрии, заметок, inference | ch09-scaling-signals.png | redrawn (четыре рисунка в одном) |
| 9 | (наша схема к разделу cross-modal) | Ворота готовности: маркер окна, handshake checkpoint, modal contract validator | ch09-readiness-gates.png | redrawn (наша схема по тексту) |
| 9 | Figure 9-14 | Reserved и preemptible обучение | ch09-preemptible-training.png | redrawn |
| 9 | Figures 9-15, 9-16 | Memory-tiered dispatch и shard-aware scheduling | ch09-shard-dispatch.png | redrawn (два рисунка в одном) |
| 9 | Figure 9-17 | Shuffle join против broadcast join | ch09-broadcast-join.png | redrawn |
| 9 | (наша схема к playbook) | Цикл predictive autoscaler | ch09-predictive-loop.png | redrawn |
| 10 | 10-1 | Inference triangle: данные, latency, compute | — | skipped: три угла описаны списком в тексте |
| 10 | 10-2 | Канонический pipeline real-time inference | ch10-inference-pipeline.png | redrawn (spec written) |
| 10 | 10-3, 10-4 | Многостадийный inference и пример data center | ch10-layered-inference.png | redrawn (spec written), две схемы в одной |
| 10 | 10-5 | Архитектура мониторинга | ch10-monitoring.png | redrawn (spec written) |
| 10 | 10-6 | Drift в пространстве embedding | — | skipped: показан числами PSI в коде (ch10_drift_psi.py) |
| 10 | 10-7 | Shadow evaluation и promotion | ch10-shadow-promotion.png | redrawn (spec written) |
| 10 | 10-8 | Жизненный цикл multimodal-запроса | — | skipped: барьер синхронизации описан в тексте и в ch10_batching.py |
| 10 | 10-9 | Tiered serving по железу | — | skipped: три уровня в таблице |
| 10 | 10-10 | Canary 90/10 | — | skipped: считается в ch10_canary_rollback.py |
| 10 | 10-11 | DAG CI/CD | — | skipped: описан списком |
| 10 | 10-12 | Граф отката | ch10-rollback.png | redrawn (spec written) |
| 10 | 10-13, 10-14 | Session loop и dual-path | ch10-lbm-session.png | redrawn (spec written), две схемы в одной |
| 11 | 11-1 | Архитектура управления: четыре слоя и каталог | ch11-governance-architecture.png | redrawn (spec written) |
| 11 | 11-2 | Стек explainability: три измерения | ch11-explainability-stack.png | redrawn (spec written) |
| 11 | 11-3 | Pipeline Автономной медицинской тележки | ch11-medical-cart.png | redrawn (spec written) |
| 11 | — | Наша схема: цепочка lineage с хэшами и событие-исправление | ch11-lineage-chain.png | own diagram (spec written) |
| 12 | 12-1 | Первое поколение pipeline контакт-центра | ch12-first-gen.png | redrawn (spec written) |
| 12 | 12-2 | Production-ready pipeline: lanes и три tier | ch12-isolated-lanes.png | redrawn (spec written) |
| 12 | 12-3 | Архитектура StreamKit при всплеске инцидента | ch12-streamkit-arch.png | redrawn (spec written) |
| 12 | 12-4 | Жизненный цикл контракта | ch12-contract-lifecycle.png | redrawn (spec written) |
| 12 | 12-5 | Матрица выбора transport | — | skipped: таблица в тексте |
| 12 | 12-6 | Изоляция очередей и backpressure | ch12-backpressure.png | redrawn (spec written) |
| 12 | 12-7 | Правила autoscaling по modality | — | skipped: таблица в тексте |
| 12 | 12-8 | Multimodal RAG по волнам | ch12-rag-staged.png | redrawn (spec written) |
| 12 | 12-9 | Неявная и явная оркестрация | — | skipped: два варианта описаны в тексте |
| 12 | 12-10 | Цикл оркестрации на краю | — | skipped: покрыт таймлайном 12-11 |
| 12 | 12-11 | Таймлайн оркестрации | ch12-orchestration-timeline.png | redrawn (spec written) |
| 12 | 12-12 | Разделение edge и cloud | ch12-edge-cloud.png | redrawn (spec written) |
| 12 | 12-13, 12-14 | Здоровье lane голоса | — | skipped: пример с метриками дан списком в тексте |
| 12 | 12-15 | Каскад по modalities на общей шкале времени | — | skipped: цепочка причин дана в тексте |
| 12 | 12-16 | Обогащение alert | — | skipped: показан блоком alert |
| 12 | 12-17 | Три слоя observability | ch12-observability-layers.png | redrawn (spec written) |
| 12 | 12-18 | Новая modality в shadow-режиме | ch12-shadow-mode.png | redrawn (spec written) |
| 12 | 12-19 | Региональный deployment с общими контрактами | ch12-regions.png | redrawn (spec written) |
| 12 | 12-20 | Dual-support deprecation, таймлайн | — | skipped: таблица по неделям в тексте |
| 12 | 12-21 | Async upgrade bridge | ch12-async-bridge.png | redrawn (spec written) |
| 12 | 12-22 | Работа при пропаже modality | — | skipped: описана в тексте |
| 12 | 12-23 | Observability по всему pipeline | — | skipped: покрыта 12-17 |
| 12 | 12-24 | Шесть стадий playbook | ch12-rca-pipeline.png | redrawn (spec written) |
