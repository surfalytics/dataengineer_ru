# Figures

| Глава | Figure | Идея | Наш файл | Статус |
|---|---|---|---|---|
| 1 | 1-1 | Analytics Engineer между Data Analyst и Data Engineer | текст | skipped: схема ролей, хватает текста |
| 1 | 1-2 | Шаги построения хранилища по ELT | ch01-elt-stack.png | redrawn: шаги ELT, зона `dbt` |
| 1 | 1-3 | Проект `dbt Core` в VS Code | нет | skipped: скриншот |
| 1 | 1-4 | Интерфейс `dbt Platform` | нет | skipped: скриншот |
| 1 | 1-5 | Папки проекта по умолчанию | ch01-project-folders.png | redrawn: папки и их роль |
| 1 | 1-6, 1-7, 1-8 | YAML: список, словарь блоком и потоком | код на странице | skipped: скриншоты YAML, на странице код |
| 1 | свой | Путь модели до хранилища | — | skipped: дублирует ch05-compile-run, в главе 1 ссылка на главу 5 |
| 1 | свой | Типы materialization | — | skipped: дублирует ch05-materializations, в главе 1 ссылка на главу 5 |
| 2 | 2-1 | Модели данных на шкале нормализации | ch02-normalization-scale.png | redrawn |
| 2 | 2-2 | Star schema: факт в центре, измерения вокруг | ch02-star-schema.png | redrawn (вместе с 2-3) |
| 2 | 2-3 | ERD star schema: sales fact и четыре измерения | ch02-star-schema.png | redrawn (одна схема с 2-2) |
| 2 | 2-4 | Snowflake: измерения разбиты на подтаблицы | ch02-star-vs-snowflake.png | redrawn: рядом со star |
| 2 | 2-5 | grain для четырёх бизнес-процессов | таблица на странице | skipped: таблица на странице, картинка ничего не добавляет |
| 2 | — | Девять шагов построения измерительной модели (наш рисунок) | ch02-build-steps.png | own |
| 3 | Table 3-1 | Сравнение `dbt Core` и `dbt Platform` | таблица на странице | redrawn: своя таблица |
| 3 | 3-1 | Вывод `pip show dbt-snowflake` | код на странице | skipped: скриншот терминала |
| 3 | 3-2 | Успешный `dbt seed` в Docker | — | skipped: скриншот терминала |
| 3 | 3-3 | Форма Snowflake с key pair | — | skipped: скриншот интерфейса |
| 3 | 3-4 | Форма подключения к Databricks | — | skipped: скриншот интерфейса |
| 3 | 3-5 | Кнопка git в Studio IDE | ch03-platform-setup.png | redrawn: шаги настройки проекта |
| 3 | 3-6 | Структура папки `models` | ch03-models-structure.png | redrawn |
| 3 | 3-7 | Папка `masterdata` | ch03-models-structure.png | redrawn вместе с 3-6 |
| 3 | own | Выбор между `dbt Core` и `dbt Platform` | ch03-core-or-platform.png | redrawn: свой |
| 3 | own | Путь от `venv` до `dbt debug` | ch03-core-setup-flow.png | redrawn: свой |
| 4 | 4-1 | Базовый `sources.yml` | код на странице | skipped: скриншот YAML, на странице код |
| 4 | 4-2 | `sources.yml` с `description`, тестами, `freshness` | код на странице | skipped: скриншот YAML, на странице код |
| 4 | 4-3 | Синтаксис `freshness` | ch04-freshness-scale.png | redrawn: пороги и переопределение |
| 4 | 4-4 | `sources.yml` с `freshness` на разных уровнях | ch04-freshness-scale.png, код | redrawn |
| 4 | 4-5 | Флажок `source freshness` в `dbt Platform` | — | skipped: скриншот интерфейса |
| 4 | 4-6 | Файл USStates.csv | код на странице | skipped: на странице свой CSV |
| 4 | own | Путь от таблицы до SQL через `source()` | ch04-sources-flow.png | redrawn: свой |
| 4 | own | `seed` или `source` | ch04-seed-or-source.png | redrawn: свой |
| 4 | own | `source_status:fresher+` | ch04-fresher-flow.png | redrawn: свой |
| 5 | 5-1 | Поток данных в стратегии `delete+insert` | ch05-incremental-strategies.png | redrawn: вместе с остальными стратегиями |
| 5 | 5-2 | Грязный `DAG`: mart-модели читают сырые таблицы | ch05-dag-modular.png | redrawn: слева |
| 5 | 5-3 | Модульный `DAG` со слоями staging и intermediate | ch05-dag-modular.png | redrawn: справа |
| 5 | 5-4 | Пересечение селекторов (`+a,+b`) | код на странице | skipped: на странице реальный результат `dbt ls` |
| 5 | 5-5 | Иерархия конфигураций | текст на странице | skipped: короткий список, схема не нужна |
| 5 | — | Материализации модели (своя) | ch05-materializations.png | own |
| 5 | — | Compile и run (своя) | ch05-compile-run.png | own |
| 6 | Tables 6-1..6-4 | Клиент 100 переехал: без истории и с историей, мета-колонки | ch06-snapshot-idea.png | redrawn: схема вместо таблиц |
| 6 | own | Выбор strategy: `timestamp` или `check` | ch06-strategy-choice.png | redrawn: свой |
| 6 | 6-1 | `left anti-join` для `hard_deletes` | запрос на странице | skipped: в тексте и в практике есть SQL |
| 6 | own | Дубли при join со снимком и два решения | ch06-downstream-join.png | redrawn: свой |
| 6 | Tables 6-9, 6-10 | Изменение между запусками снимка теряется | ch06-missed-change.png | redrawn |
| 6 | Tables 6-5..6-8 | Результаты запросов к снимку | код и вывод на странице | skipped: на странице реальный вывод |
| 7 | 7-1 | Где задать схему разработки в `Studio IDE` | — | skipped: скриншот интерфейса |
| 7 | 7-2 | Страница `Environment Variables` в `dbt Platform` | — | skipped: скриншот интерфейса |
| 7 | own | Jinja превращается в SQL до запуска в хранилище | ch07-jinja-compile.png | redrawn: свой |
| 7 | own | Цикл `for` и макрос `get_order_statuses` (листинги 7-6, 7-7, 7-8) | ch07-loop-expansion.png | redrawn: свой |
| 7 | own | `generate_schema_name`: dev и prod (листинг 7-9, рис. 7-1) | ch07-schema-name.png | redrawn: свой |
| 7 | own | `var` и `backfill_date` в `incremental`-модели | ch07-backfill.png | redrawn: свой |
| 8 | 8-1 | Доступ ролей Transformer и HR_Transformer к исходным данным | ch08-roles-masking.png | redrawn: верхняя часть схемы |
| 8 | 8-2 | Доступ ролей HR_Analytics и Analytics к целевым таблицам (маскирование) | ch08-roles-masking.png | redrawn: нижняя часть схемы |
| 8 | 8-3 | Порядок выполнения хуков | ch08-hook-order.png | redrawn |
| 8 | — | Виды хуков и где они задаются (наша схема) | ch08-hook-kinds.png | own |
| 8 | — | Лог запуска: `on-run-start` создаёт таблицу, `on-run-end` пишет `results` | ch08-run-log.png | own |
| 9 | 9-1 | `schema.yml` с `unique`, `not_null`, `accepted_values`, свой `not_negative`, `relationships` | код на странице | skipped: скриншот YAML, на странице код |
| 9 | 9-2 | `severity`, `error_if`, `warn_if` в YAML | ch09-severity-flow.png, код | redrawn: как число строк даёт `pass` / `warn` / `error` |
| 9 | 9-3 | Синтаксис тестов для `model` | ch09-test-levels.png | redrawn: уровни `model`, `source`, `seed`, `snapshot` на одной схеме |
| 9 | 9-4 | Синтаксис тестов для `source` | ch09-test-levels.png | redrawn вместе с 9-3 |
| 9 | 9-5 | Синтаксис тестов для `seed` | ch09-test-levels.png | redrawn вместе с 9-3 |
| 9 | 9-6 | Синтаксис тестов для `snapshot` | ch09-test-levels.png | redrawn вместе с 9-3 |
| 9 | 9-7 | Сбой теста в `dbt Platform` | — | skipped: скриншот интерфейса |
| 9 | own | Виды тестов: `data test` (`singular`, `generic`) и `unit test` | ch09-test-kinds.png | own |
| 9 | own | Схема `unit test` Arrange / Act / Assert | ch09-unit-aaa.png | own |
| 10 | 10-1, 10-2, 10-3, 10-5, 10-6, 10-7, 10-9, 10-10, 10-21, 10-22 | Скриншоты интерфейса `dbt Catalog` (главная, поиск, `lineage`, `column-level lineage`, тесты, свежесть, рекомендации, классический вид) | — | skipped: скриншоты, идею передаёт текст |
| 10 | 10-4 | Линзы `lineage` (5 штук) | — | skipped: перечислены в тексте |
| 10 | 10-8, 10-19, 10-20 | Вид production / staging, настройка job для docs | ch10-catalog-setup.png | redrawn |
| 10 | 10-11, 10-14, 10-15, 10-16 | YAML: описания, `meta`, картинки | код на странице | redrawn как YAML-код |
| 10 | 10-12, 10-13 | `doc block` и ссылка `doc()` | ch10-doc-blocks.png | redrawn |
| 10 | 10-17, 10-18 | Личные docs в IDE | ch10-catalog-setup.png (верхняя строка) | redrawn |
| 10 | 10-23 | `dbt Copilot` | — | skipped: скриншот |
| 10 | 10-24 | `Codegen`: пример YAML | текст | skipped: скриншот |
| 10 | — | Что читает и что строит `dbt docs generate` | ch10-docs-generate.png | own |
| 10 | — | Цикл поддержки документации | ch10-docs-cycle.png | own |
| 11 | 11-1, 11-2 | Feature branching и две среды | ch11-git-environments.png | redrawn: верхняя половина |
| 11 | 11-3, 11-4 | Gitflow и три среды | ch11-git-environments.png | redrawn: нижняя половина |
| 11 | 11-5 | `profiles.yml` с `dev` и `prod` | код на странице | skipped: скриншот YAML, на странице свой код |
| 11 | 11-6 | Настройка job в `dbt Platform` | — | skipped: скриншот интерфейса |
| 11 | 11-7 | Синтаксис cron | таблица на странице | skipped: таблица в тексте |
| 11 | 11-8 | CI-`target` в `profiles.yml` | код на странице | skipped: скриншот YAML |
| 11 | 11-9, 11-10 | Подключение GitHub и статус CI | — | skipped: скриншоты; идея в ch11-slim-ci.png |
| 11 | Table 11-1 | Паттерны развёртывания `dbt` open source | ch11-deploy-ladder.png | redrawn: лестница сложности |
| 11 | own | `Slim CI` и `state:modified+` | ch11-slim-ci.png | redrawn: свой |
| 11 | own | Три вида мониторинга | ch11-monitoring.png | redrawn: свой |
| 12 | 12-1 | `groups.yml`: группы finance и sales | код на странице | skipped: скриншот YAML, на странице код |
| 12 | 12-2 | Группы в `dbt_project.yml` | код на странице | skipped: скриншот YAML, на странице код |
| 12 | 12-3 | `access` в YAML модели | код на странице | skipped: скриншот YAML, на странице код |
| 12 | 12-4 | `cross-project ref` Sales -> Finance | ch12-cross-project-ref.png | redrawn |
| 12 | 12-5 | `contract` модели `orders` | код на странице | skipped: скриншот YAML, на странице код |
| 12 | 12-6 | Две версии модели `orders` | ch12-model-versions.png | redrawn: свой вариант, с потребителями |
| 12 | 12-7, 12-8 | `lineage` между проектами | — | skipped: скриншоты dbt Platform |
| 12 | 12-9 | Цепочка `job` между проектами | — | skipped: скриншот интерфейса, на странице текст |
| 12 | Table 12-1 | Уровни `access` | ch12-access-levels.png | redrawn |
| 12 | own | Принципы `data mesh` и функции `dbt Mesh` | ch12-mesh-overview.png | redrawn: свой |
| 13 | — | В главе нет рисунков, только листинги кода | — | skipped: нет figures в книге |
| 13 | own | «Метрики-спагетти» и одно определение | ch13-metric-spaghetti.png | redrawn: свой |
| 13 | own | Четыре слоя архитектуры: Semantic Interfaces, MetricFlow, Service Layer, APIs | ch13-architecture.png | redrawn: свой |
| 13 | own | Из чего состоит semantic model (Listing 13-1) | ch13-semantic-model.png | redrawn: свой |
| 13 | own | Пять видов метрик | ch13-metric-types.png | redrawn: свой |
| 0 | свой | Карта книги: 13 глав в четырёх группах (наша группировка) | ch00-book-map.png | own: обзор книги |
