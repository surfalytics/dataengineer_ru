# Код конспекта

## Статус примеров

| Глава | Пример | Файл | Статус |
|---|---|---|---|
| 1 | Разброс оценки модели: данные и шум | ch01_noise.py | ok (same x6) |
| 1 | Проверка контракта таблицы visits в DuckDB | ch01_contract_check.py | ok (same x6) |
| 1 | Активные клиенты: тихий сбой после изменения источника (SQL, DuckDB) | ch01_active_customers.sql | ok |
| 1 | Запуск секций SQL (служебный) | run_sql_sections.py | ok |
| 1 | SQL из книги (запрос активных клиентов, MySQL) | — | заменён нашим SQL на DuckDB |
| 2 | Kelp: три способа посчитать среднюю оценку, доля владельцев, MTTD и MTTR (SQL, DuckDB) | ch02_quality_metrics.sql | ok |
| 2 | Проверка четырёх видов ожиданий (schema, semantics, SLA, PII) и журнал нарушений | ch02_expectations_check.py | ok (same x6) |
| 3 | Число возможных связей и охват уведомления | ch03_connections.py | ok |
| 3 | Реестр consumer: кого предупреждать об изменении (SQL, DuckDB) | ch03_change_impact.sql | ok |
| 3 | Проверка дрейфа по порогам из контракта (YAML + DuckDB) | ch03_drift_check.py | ok |
| 4 | Профилирование таблицы заказов в DuckDB (пропуски, срезы) | ch04_profiling.sql | ok |
| 4 | Проверка pull request по контракту: block и alert | ch04_pr_check.py | ok (same x6) |
| 4 | Код `product_operations.py` из книги (шаг 7) | — | заменён нашим примером: в книге это фрагмент без данных |
| 5 | Спецификация контракта (YAML), проверка спецификации, схемы и значений в DuckDB | ch05_spec_check.py | ok (same x6) |
| 5 | Проверка схемы в CI: временная база против реестра | ch05_schema_gate.py | ok (same x6) |
| 5 | Ворота staging: правила, отчёт о нарушениях, карантин (SQL, DuckDB) | ch05_staging_gate.sql | ok |
| 5 | JSON-спецификация object_images (Postgres) и aquarium-схема из книги | — | заменены нашим примером deals (YAML) |
| 6 | Девять измерений качества DAMA: контракт в YAML и отчёт о нарушениях в DuckDB | ch06_dimensions.py | ok (same x6) |
| 6 | Статический анализ (ast) и оповещение «5 W и 1 H» | ch06_sca_alert.py | ok (same x6) |
| 6 | Write-audit-publish и карантин в DuckDB (SQL по секциям) | ch06_wap.sql | ok |
| 6 | Код из книги | — | в главе нет кода |
| 7 | Контракт JSON, каталог из information_schema, детекторы покрытия и нарушений, пять шагов сценария (DuckDB вместо Postgres) | ch07_violation_demo.py | ok (same x6) |
| 7 | Контракт как таблица, каталог, отчёт о нарушениях и три задания (SQL, DuckDB) | ch07_catalog.sql | ok |
| 7 | Alembic, docker-compose, GitHub Actions, unittest из репозитория книги | — | не запускается: нужен репозиторий книги и Docker, показываем нашу версию на DuckDB |
| 8 | Проверка спецификации контракта (JSON Schema, черновик AI и проверенный контракт) | ch08_spec_validate.py | ok (same x6) |
| 8 | Карантин, PII и CDC против semantic events (SQL, DuckDB) | ch08_runtime.sql | ok |
| 8 | JSON-шаблон контракта Adevinta Spain | — | заменён нашим JSON и проверкой в ch08_spec_validate.py |
| 9 | Стоимость инцидентов с данными и сравнение до/после контрактов (SQL, DuckDB) | ch09_incident_cost.sql | ok |
| 9 | Контракт на таблицу ставок auction_bids: правило объёма (auto-bid в Convoy) | ch09_bid_contract.py | ok (same x6) |
| 9 | Запуск обоих примеров (служебный) | ch09_run_all.sh | ok |
| 10 | Анализ влияния, сдвиг смысла, задания (SQL, DuckDB) | ch10_impact.sql | ok |
| 10 | Контракт в YAML и отчёт о нарушениях | ch10_contract_report.py | ok (same x6) |
| 10 | Код в книге: нет | — | — |
| 11 | Матрица решений, квадранты участников и рисков, порог 75% (SQL, DuckDB) | ch11_pilot_decisions.sql | ok |
| 11 | Контракт пилота shipping_cost_ledger и отчёт о нарушениях | ch11_pilot_contract.py | ok (same x6) |
| 12 | Метрики внедрения в DuckDB: воронка, coverage, алерты, тикеты до и после | ch12_metrics.sql | ok |
| 12 | Минимальное дерево метрик (MVMT) в YAML и проверка правил на Python | ch12_metric_tree.py | ok (same x6) |
