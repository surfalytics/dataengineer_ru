# Код конспекта

## Статус примеров

| Глава | Пример | Файл | Статус |
|---|---|---|---|
| 1 | Data contract: приём, карантин, отклонение (pillow + numpy) | `ch01_contract.py` | ok |
| 1 | Entity resolution: правила, похожесть имён, очередь человека | `ch01_entity_resolution.py` | ok |
| 1 | DuckDB: manifest, проверка контракта, окна, векторный поиск (`array_cosine_similarity`) | `ch01_manifest.sql` | ok |
| 1 | Playbook книги (Granite-Lite: main.py, FastAPI) | — | не запускается: репозиторий книги, на странице только пересказ |
| 2 | Два правила: единое пространство и сжатие (numpy) | `ch02_snippet.py` | ok |
| 2 | Мини feature store: три учебных encoder'а, нормализация, кросс-модальная проверка (pillow + numpy) | `ch02_feature_store.py` | ok |
| 2 | Сжатие векторов, IVF и три стадии retrieval на 20 000 векторах (numpy + scikit-learn) | `ch02_retrieval.py` | ok |
| 2 | DuckDB: staged retrieval, hot/cold, обрезка и биты | `ch02_practice.sql` | ok |
| 2 | Playbook книги (FastAPI, Milvus, PostgreSQL, ResNet18, MiniLM) | — | не запускается: репозиторий книги и скачивание моделей, на странице пересказ и наш мини-аналог |
| 3 | Слой представления: типизированные объекты, контракт, provenance | `ch03_representation.py` | ok |
| 3 | Сборка состояния во времени: event time, идемпотентность, replay | `ch03_temporal_state.py` | ok |
| 3 | Decision bundle: фильтры, ранжирование, редакция, бюджет, хэш (mock embedding) | `ch03_decision_bundle.py` | ok |
| 3 | DuckDB: гибридный поиск, состояние из журнала, бюджет контекста | `ch03_context.sql` | ok |
| 3 | Playbook книги (Document AI, Vertex AI, Vector Search) | — | не запускается: нужен облачный аккаунт, на странице только пересказ |
| 4 | DLQ по modality: проверки, код причины, reprocessing (pillow + numpy) | `ch04_dlq.py` | ok |
| 4 | ELT и эволюция схемы: re-embedding из raw, трассировка provenance | `ch04_schema_evolution.py` | ok |
| 4 | Playbook ByteEats: заказ, кадры, QA по эталону, PCA, поиск похожих (pillow, sklearn) | `ch04_bowl_qa.py` | ok |
| 4 | DuckDB: метаданные файлов, SLA по modality, DLQ, векторный поиск | `ch04_ingestion.sql` | ok |
| 4 | Вызов реальной модели (CLIP, Vertex AI) | — | не запускается: нужны модель и ключ API, на странице только пересказ |
| 5 | Формы tensor и embedding по modality (pillow + numpy, мок-encoders) | `ch05_tensors.py` | ok |
| 5 | Выравнивание по времени, early fusion, веса по SNR, пропавший radar | `ch05_fusion.py` | ok |
| 5 | DuckDB: offline/online store, point-in-time ASOF JOIN, array_cosine_similarity, list_concat | `ch05_features.sql` | ok |
| 5 | Playbook книги (Waymo, Sentence-BERT, multimodal_feature_pipeline.py) | — | не запускается: репозиторий и данные Waymo, на странице только пересказ |
| 6 | Векторный поиск: точный и IVF (recall), pre- и post-filter (numpy, sklearn, mock embedding) | `ch06_vector_search.py` | ok |
| 6 | Граф: правило RELATED_TO 72 ч, обход на 2 шага | `ch06_graph.py` | ok |
| 6 | Кэш в 3 уровня, TTL, ключ с версией модели | `ch06_cache.py` | ok |
| 6 | DuckDB: tiering, array_cosine_similarity с фильтром, рекурсивный CTE | `ch06_storage.sql` | ok |
| 6 | Playbook книги (Neo4j, Redis, Streamlit, sentence-transformers, CLIP) | — | не запускается: нужны Neo4j, Redis и модели; на странице пересказ и аналог на Python |
| 7 | Fusion по event time, late data, inference router (numpy) | `ch07_fusion_router.py` | ok |
| 7 | Мониторы drift и ворота переобучения (numpy) | `ch07_drift_monitor.py` | ok |
| 7 | FedAvg с учётом modality и ворота (numpy) | `ch07_fedavg.py` | ok |
| 7 | DuckDB: ASOF JOIN, fallback, drift | `ch07_streaming.sql` | ok |
| 7 | Playbook книги (preprocess.py, fusion_router.py, gRPC-клиент) | — | не запускается: репозиторий книги, на странице свои версии |
| 7 | Окно fusion на примере книги (t1-t3, s1-s2) | `ch07_fusion_window.py` | ok |
| 7 | Правила router: очередь и entropy | `ch07_router_rules.py` | ok |
| 7 | Объединение обновлений с учётом modality | `ch07_fed_merge.py` | ok |
| 8 | Experiment tracking: тройка data/code/config и ID эксперимента | `ch08_tracking.py` | ok |
| 8 | Temporal alignment: допуски, interpolation, inner join (numpy) | `ch08_alignment.py` | ok |
| 8 | Drift sentinels по `modality`, sustained-правило, ворота promotion (numpy, scipy) | `ch08_drift_gate.py` | ok |
| 8 | DuckDB: alignment через LATERAL, журнал экспериментов, sustained drift | `ch08_mlops.sql` | ok |
| 8 | Playbook книги (Oxford RobotCar, XGBoost, FastAPI, Airflow) | — | не запускается: репозиторий книги и датасет, на странице только пересказ |
| 9 | Сигналы автомасштабирования по modality против общего правила CPU > 70% (pandas) | `ch09_scaling_signals.py` | ok |
| 9 | Semantic-aware repartitioning и порог speculative execution (numpy, seed 9) | `ch09_repartition.py` | ok |
| 9 | Ворота готовности: end-of-window marker, modal contract validator, token budget | `ch09_readiness_gate.py` | ok |
| 9 | DuckDB: tiering запросов, p95, демотирование хранилища, готовность окна (`list_has_all`) | `ch09_practice.sql` | ok |
| 9 | Playbook книги: Modal + predictive autoscaler (serverless_multimodal_pipeline.py, predictive_autoscaler.py) | — | не запускается: нужны аккаунт Modal, GPU и LLM API; на странице только пересказ |
| 10 | Drift sensors: PSI по каждой modality (numpy, mock-embeddings) | `ch10_drift_psi.py` | ok |
| 10 | Composite manifest, canary 90/10, граф отката | `ch10_canary_rollback.py` | ok |
| 10 | Length-bucketed batching, барьер с timeout, INT8 quantization | `ch10_batching.py` | ok |
| 10 | DuckDB: журнал inference по версиям, feedback, векторный поиск | `ch10_inference_log.sql` | ok |
| 10 | Playbook книги (RLBench, ResNet18, FastAPI, Docker, simulate_canary.py) | — | не запускается: репозиторий книги, нужны torch и данные RLBench; на странице только пересказ |
| 11 | Цепочка lineage с хэшами, проверка, событие-исправление | `ch11_lineage_chain.py` | ok |
| 11 | Скрытие PHI (HMAC-псевдоним), RBAC, журнал доступа | `ch11_redaction_rbac.py` | ok |
| 11 | Аудит смещения по цвету упаковки (pandas, синтетика) | `ch11_bias_audit.py` | ok |
| 11 | Выбросы в embedding и окклюзия кадра (numpy, pillow) | `ch11_robustness.py` | ok (на странице только пересказ результата) |
| 11 | DuckDB: каталог активов, регион, каскад удаления | `ch11_governance.sql` | ok |
| 11 | Playbook книги (Autonomous Medical Cart) | — | не запускается: репозиторий книги и внешние датасеты, на странице пересказ |
| 12 | Fusion bus: контракт, дедупликация по ключу, окно прихода, null (python) | `ch12_fusion.py` | ok |
| 12 | Цикл оркестрации: состояния потоков, свежесть KB | `ch12_orchestrator.py` | ok |
| 12 | Адаптивное управление ASR по нагрузке | `ch12_asr_control.py` | ok |
| 12 | Мост проекции embedding 8 -> 12 измерений (numpy, lstsq) | `ch12_bridge.py` | ok |
| 12 | DuckDB: слой 2 мониторинга, поэтапный RAG (`array_cosine_similarity`), ворота shadow mode | `ch12_ops.sql` | ok |
| 12 | Playbook LEMMA-RCA (репозиторий книги, скачивание датасета, ключ Claude) | — | не запускается: репозиторий и датасет книги, на странице только пересказ |
