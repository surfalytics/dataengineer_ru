# Код конспекта Unlocking dbt

## Запуск

Python 3.12, dbt-core 1.12.8, dbt-duckdb 1.11.1 и DuckDB 2.0.1 (версии в requirements.txt). Команды — из корня репозитория.

```sh
uv venv --python 3.12 scripts/unlocking-dbt-code/.venv
uv pip install --python scripts/unlocking-dbt-code/.venv/bin/python -r scripts/unlocking-dbt-code/requirements.txt
scripts/unlocking-dbt-code/.venv/bin/python -I scripts/unlocking-dbt-code/chNN_<имя>.py
```

Книга работает с облачным хранилищем, у нас проекты dbt работают на DuckDB. Каждая глава хранит свой проект в папке chNN_<имя>/, а скрипт chNN_run.py собирает его через Python API dbt и печатает результат.

## Статус примеров

| Глава | Пример | Файл | Статус |
|---|---|---|---|
| 1 | `dbt build`, `compiled` и `run`, `incremental`, регистр в `--select`, YAML на DuckDB | ch01_run.py, ch01_intro_dbt/ | ok |
| 1 | Практика: шаги `staging`, `table`, `incremental` в чистом SQL (DuckDB) | блоки `sql` на странице | ok |
| 2 | Измерение `Type 2`, таблицы фактов, `data tests` на DuckDB | ch02_run.py, ch02_data_modeling/ | ok |
| 2 | Практика: star и snowflake, Type 1 и Type 2, агрегат на DuckDB | блоки `sql` на странице, ch02_practice_*.sql | ok |
| 3 | `dbt init`, `dbt debug`, три `target`, слои `staging`, `intermediate`, `marts`, `masterdata` на DuckDB | ch03_run.py, ch03_setup_project/ | ok |
| 3 | Практика: проверки имён моделей и ключа измерения в SQL (DuckDB) | блоки `sql` на странице | ok |
| 4 | `source`, `seed`, `ref`, `source freshness`, `source_status:fresher+` на DuckDB | ch04_run.py, ch04_sources_seeds/ | ok |
| 4 | Практика: проверки руками в SQL (DuckDB) | блоки `sql` на странице | ok |
| 5 | `view`, `table`, `incremental` (`merge`, `delete+insert`, `append`), `ephemeral`, Python-модель, иерархия конфигураций и `node selection` на DuckDB | ch05_run.py, ch05_models/ | ok |
| 5 | `insert_overwrite`, `materialized_view`: у DuckDB нет такой поддержки | пересказ без запуска | не запускается: нужны BigQuery, Spark или другая платформа |
| 5 | Практика: `view` и `table`, `merge`, `append`, `delete+insert` руками в SQL (DuckDB) | блоки `sql` на странице | ok |
| 6 | `snapshot`: `timestamp`, `check` (`all`, список, хеш), `hard_deletes`, смена схемы, join со снимком на DuckDB | ch06_run.py, ch06_snapshots/ | ok |
| 6 | Практика: версии клиента, активная версия, точка во времени, удалённые строки (SQL, DuckDB) | блоки `sql` на странице | ok |
| 7 | Выражения, переменные, `if`, `for`, фильтры, пробелы (`analyses/`) на DuckDB | ch07_run.py, ch07_jinja_macros/analyses/ | ok |
| 7 | Макросы `phone_number_formatter`, `get_order_statuses`, `generate_schema_name`, цикл `for` в `model` | ch07_run.py, ch07_jinja_macros/macros/, models/ | ok |
| 7 | `target`, `adapter`, `var`, `env_var`, `run_query`, `this`: `incremental`-модель с `backfill_date` | ch07_run.py, ch07_jinja_macros/models/marts/events_inc.sql | ok |
| 7 | Пакеты (`packages.yml`, `dbt_utils`, `codegen` и др.) | — | не запускается: нужна сеть для `dbt deps`, пересказ |
| 7 | Практика: цикл, формат телефона, backfill в SQL (DuckDB) | блоки `sql` на странице | ok |
| 8 | `pre-hook`, `post-hook`, `on-run-start`, `on-run-end`, `results`, порядок хуков, `transaction: false`, `run-operation` на DuckDB | ch08_run.py, ch08_hooks/ | ok (в DuckDB нет ролей и masking policy: смена параметра сессии и комментарии к колонкам) |
| 8 | `generate_model_yaml` из `codegen` | не запускается: нужен пакет из сети, пересказ в тексте | n/a |
| 9 | `generic test`, `singular test`, `severity`, `--store-failures`, `unit test`, `indirect selection` на DuckDB | ch09_run.py, ch09_tests/ | ok |
| 9 | Практика: проверки руками в SQL (DuckDB) | блоки `sql` на странице | ok |
| 9 | `dbt-utils` и `dbt-expectations` | блок `yaml` на странице | не запускается: нужен `dbt deps` и доступ к hub.getdbt.com |
| 10 | Проект: описания, `doc block`, `meta`, картинка, `dbt docs generate`, чтение `manifest.json` и `catalog.json`, покрытие описаниями | ch10_run.py + ch10_documentation/ | ok |
| 10 | `dbt docs serve`, `dbt Catalog`, `dbt Copilot`, reader-аккаунты | — | не запускается: нужен браузер или `dbt Platform` (пересказано) |
| 10 | `Codegen`: `generate_model_yaml`, `generate_source` | — | не запускается: пакет не ставили (пересказано) |
| 10 | Раздел «Практика в DuckDB»: покрытие описаниями в SQL | страница | ok (DuckDB) |
| 11 | `target` dev/ci/prod, `state:modified+`, `--defer`, сбой теста в prod на DuckDB | ch11_run.py, ch11_production/ | ok |
| 11 | Практика: проверка в SQL (DuckDB) | блоки `sql` на странице | ok |
| 11 | Workflow GitHub Actions для prod и CI | ch11_production/github-actions-*.yml | не запускается: нужен GitHub Actions |
| 12 | `groups`, `access`, `contract`, `constraint`, `model versions` на DuckDB | ch12_run.py, ch12_mesh/ | ok |
| 12 | `cross-project ref`, `dependencies.yml` с `projects`, цепочка `job` | — | не запускается: нужен dbt Platform, на странице только пересказ |
| 12 | Практика: `contract` и версии руками в SQL (DuckDB) | блоки `sql` на странице | ok |
| 13 | `semantic models`, метрики 5 видов, `non_additive_dimension`, `saved query`, запросы MetricFlow (`mf query`) на DuckDB | ch13_run.py, ch13_semantic_layer/ | ok (нужен `dbt-metricflow==0.16.0`, см. requirements-ch13.txt) |
| 13 | Практика: «метрики-спагетти» руками в SQL (DuckDB) | блоки `sql` на странице | ok |
| 13 | `dbt sl`, JDBC, GraphQL, Python SDK `dbt-sl-sdk`, `exports`, CI `dbt sl validate` | блоки на странице | не запускается: нужен `dbt Platform` |
