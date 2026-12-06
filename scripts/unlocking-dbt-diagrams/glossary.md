# Глоссарий: Unlocking dbt, 2nd Edition (Cameron Cyr, Dustin Dorsey)

Единые слова для всех глав. Правила: навык `book-summary`, раздел «Translation guide».
Колонка «Как пишем»: термин в обратных кавычках = оставляем английским; обычное слово = пишем по-русски. Формы взяты из глоссариев Analytics Engineering with SQL and dbt, Kimball и Data Quality Fundamentals.

| English | Как пишем | Не писать | Пояснение |
|---|---|---|---|
| dbt model | `model` | модель dbt | `SELECT`-запрос в файле, который `dbt` превращает в таблицу или `view` |
| materialization | `materialization` | материализация | Способ, как `dbt` сохраняет модель: `view`, `table`, `incremental`, `ephemeral` |
| view (materialization) | `view` | вью | Модель сохраняется как виртуальная таблица: запрос выполняется при каждом чтении |
| table (materialization) | `table` | — | Модель сохраняется как таблица с данными, её пересоздают при каждом запуске |
| incremental model | `incremental`-модель | инкрементальная модель | Обрабатывает только новые или изменённые строки |
| incremental strategy | стратегия загрузки (`incremental_strategy`) | — | Как `incremental`-модель пишет строки: `append`, `merge`, `delete+insert`, `insert_overwrite` |
| full refresh | `full refresh` | полное обновление | Пересборка `incremental`-модели с нуля (`--full-refresh`) |
| ephemeral model | `ephemeral`-модель | — | Не создаёт объект в базе, встраивается в другие модели как CTE |
| seed | `seed` | сид | CSV-файл в проекте, который `dbt` загружает как таблицу |
| snapshot | `snapshot` | — | Хранит историю изменений строк источника (как `SCD2`) |
| check strategy / timestamp strategy | `check` / `timestamp` strategy | — | Два способа найти изменённую строку в `snapshot`: по списку колонок или по колонке времени |
| slowly changing dimension | `SCD` | — | Измерение, которое меняется со временем. `SCD2` хранит каждую версию строки отдельно |
| source | `source` | — | Исходная таблица, объявленная в YAML. Общий смысл «источник данных» пишем по-русски |
| source freshness | `source freshness` | — | Проверка, как давно в таблицу `source` пришли новые данные (`dbt source freshness`) |
| macro | макрос (`macro`) | — | Функция на Jinja для повторного SQL-кода |
| Jinja | Jinja | — | Шаблонизатор, на котором `dbt` подставляет код в SQL |
| package | пакет (`package`) | — | Готовая библиотека макросов и моделей для `dbt` (`dbt-utils`, `codegen`) |
| hook | `hook` | хук | SQL-команда, которую `dbt` запускает до или после модели или всего запуска |
| pre-hook / post-hook | `pre-hook` / `post-hook` | — | Hook до модели / после модели. Для всего запуска: `on-run-start`, `on-run-end` |
| data test | `data test` | — | Проверка данных после сборки модели. С версии 1.8 ключ в YAML называется `data_tests` |
| generic test | `generic test` | общий тест | Готовый переиспользуемый тест: `unique`, `not_null`, `accepted_values`, `relationships` |
| singular test | `singular test` | — | Тест как отдельный SQL-файл: запрос возвращает строки, которые нарушают правило |
| unit test | `unit test` | юнит-тест | Проверка логики модели на небольших заданных строках, не на реальных данных |
| test severity | `severity` | — | Что делает тест при сбое: `warn` или `error` (`warn_if`, `error_if`) |
| doc block | `doc block` | — | Блок описания в Markdown, который можно подставить в несколько мест документации |
| exposure | `exposure` | экспозиция | Описание внешнего потребителя моделей: дашборд, отчёт, приложение |
| data lineage | `lineage` | линидж | Откуда пришли данные и куда пошли |
| lineage graph | граф `lineage` | — | Граф зависимостей моделей, `dbt` строит его по `ref()` и `source()` |
| column-level lineage | `column-level lineage` | — | `lineage` на уровне колонок, а не таблиц |
| DAG | `DAG` | — | Направленный граф зависимостей без циклов: так `dbt` упорядочивает модели |
| node selection | `node selection` | — | Выбор моделей для запуска: имена, теги, `+`, `state:modified` |
| Slim CI | `Slim CI` | — | CI, который собирает только изменённые модели и всё, что от них зависит |
| CI/CD | `CI/CD` | — | Непрерывная интеграция и доставка кода |
| pull request | `pull request` | — | Запрос на слияние ветки с обзором кода |
| linting | `linting` | линтинг | Автоматическая проверка стиля SQL (например, SQLFluff) |
| deployment | развёртывание (`deploy`) | — | Запуск проекта в рабочей среде |
| job | `job` | — | Запланированный запуск команд `dbt` в `dbt Cloud` |
| environment | среда (`environment`) | — | Набор настроек запуска: development или production |
| target | `target` | — | Вариант подключения внутри `profile` (`dev`, `prod`) |
| profile | `profile` | — | Блок подключения к хранилищу в `profiles.yml` |
| orchestration | оркестрация | — | Запуск задач по расписанию и зависимостям (Airflow, Dagster, Prefect) |
| pipeline | `pipeline` | пайплайн | Цепочка шагов, которая переносит и преобразует данные |
| idempotency | идемпотентность | — | Повторный запуск даёт тот же результат |
| backfill | `backfill` | — | Пересчёт данных за прошлые периоды |
| ETL / ELT | `ETL` / `ELT` | — | Extract, Transform, Load в разном порядке |
| staging model | `staging`-модель | — | Первый слой: чистка и переименование сырых данных |
| intermediate model | `intermediate`-модель | — | Промежуточные шаги логики между `staging` и `mart` |
| mart model | `mart`-модель | — | Итоговая модель для бизнеса |
| data mart | витрина данных (`data mart`) | — | Готовый набор таблиц для одной области бизнеса |
| one big table | `one big table` (`OBT`) | — | Одна широкая таблица, где факты уже соединены с измерениями |
| fact table | таблица фактов (`fact table`) | факт-таблица | Измеримые события: заказы, продажи |
| dimension table | таблица измерений (`dimension table`) | — | Описание контекста фактов: клиент, товар, дата |
| grain | `grain` | зернистость | Что означает одна строка таблицы |
| surrogate key | `surrogate key` | суррогатный ключ | Искусственный ключ, не связанный с бизнесом |
| Data Vault | `Data Vault` | — | Моделирование через `hub`, `link`, `satellite` |
| data mesh | `data mesh` | — | Подход: данными владеют доменные команды |
| model contract | `model contract` | — | Настройка `contract` в `dbt`: запуск падает, если колонки или типы модели не совпадают с описанием |
| data contract | `data contract` | дата-контракт | Соглашение о схеме, смысле и качестве данных между `producer` и `consumer` |
| model access | `access` (`public`, `protected`, `private`) | — | Кто может делать `ref` на модель: все проекты, своя группа или только свой проект |
| model version | `model version` | — | Версия модели в YAML. Старую версию держат, пока потребители не перейдут |
| cross-project ref | `cross-project ref` | — | `ref` на `public`-модель другого проекта в `dbt Mesh` |
| semantic layer | `semantic layer` | семантический слой | Единые определения метрик над моделями |
| semantic model | `semantic model` | семантическая модель | YAML-описание модели: `entities`, `dimensions`, `measures` |
| entity (semantic layer) | `entity` | — | Ключ, по которому `semantic layer` связывает модели. Обычная «сущность» из моделирования — отдельный термин |
| dimension (semantic layer) | `dimension` | — | Атрибут, по которому режут метрику: дата, статус |
| measure | `measure` | — | Числовое поле с агрегацией: `sum`, `count_distinct` |
| metric | метрика (`metric`) | — | Показатель для бизнеса, построен на `measure`. Виды: `simple`, `ratio`, `cumulative`, `derived`, `conversion` |
| saved query | `saved query` | — | Сохранённый запрос к метрикам с набором `dimensions` и фильтров |
| time spine | `time spine` | — | Таблица всех дат, нужна для метрик по времени |
| data build tool | dbt (data build tool) | — | Прежнее полное имя `dbt`. Сокращение `dbt` пишем без кавычек как название продукта |
| dbt Platform | dbt Platform | — | Платный облачный продукт `dbt Labs`. Название с 2025 года |
| open source dbt | open source `dbt` | — | Бесплатный код `dbt`: старый движок `dbt Core` на Python и новый Fusion на Rust |
| Fusion engine | движок Fusion | — | Новый движок `dbt` на Rust: быстрая компиляция и проверка SQL |
| Analytics Engineer | Analytics Engineer | аналитический инженер | Роль между Data Analyst и Data Engineer. Название роли пишем как в книге |
| adapter | адаптер (`adapter`) | — | Плагин, который подключает `dbt` к конкретному хранилищу (`dbt-duckdb`) |
| dbt Canvas / dbt Copilot | dbt Canvas / dbt Copilot | — | Визуальный редактор и AI-помощник `dbt Platform`. Названия продуктов |
| YAML array / dictionary | список / словарь (`array`, `dictionary`) | — | Два вида структур в YAML: значения с дефисом и пары ключ-значение |
| properties vs configuration file | файл свойств / файл настроек | — | `dbt_project.yml` задаёт настройки, остальные YAML описывают ресурсы |
| compiled SQL | скомпилированный SQL | — | Модель после замены Jinja: чистый `SELECT` в `target/compiled` |
| data model | модель данных | — | Чертёж: какие объекты, колонки и связи нужны. Не путать с `model` в `dbt` |
| normalization | нормализация | — | Правила, которые убирают дубли и держат данные целыми. Запись быстрая, чтение медленнее |
| denormalization | денормализация | — | Намеренные дубли ради быстрого чтения |
| third normal form | `3NF` | — | Реляционная модель: нет дублей, каждая колонка зависит от ключа |
| star schema | `star schema` | звёздная схема | Таблица фактов в центре, таблицы измерений вокруг, один `join` до каждой |
| snowflake schema | `snowflake schema` | снежинка | Измерения разбиты на подтаблицы, нужно больше `join` |
| hub / link / satellite | `hub`, `link`, `satellite` | хаб, сателлит | Три вида таблиц в `Data Vault` |
| bus matrix | `bus matrix` | — | Таблица: бизнес-процессы в строках, измерения в столбцах |
| Source-to-Target Mapping | `STTM` | — | Таблица соответствия колонок источника и колонок итоговой модели |
| entity relationship diagram | `ERD` | — | Схема таблиц и связей между ними |
| business key | бизнес-ключ | `business key` | Первичный ключ из системы-источника |
| dimension key | `dimension key` | — | Ключ строки измерения в хранилище. Лучше `hash` |
| hash | `hash` | хэш | Значение, которое считается из колонок и меняется, если они меняются |
| stakeholder | `stakeholder` | — | Человек из бизнеса, чьи вопросы закрывает модель |
| aggregated fact table | агрегированная таблица фактов | — | Таблица фактов с итогами на более крупном `grain` |
| operational model | операционная модель | — | Быстрый отчёт прямо поверх сырых данных, часто в формате `one big table` |
| Type 0 / Type 1 / Type 2 | `Type 0`, `Type 1`, `Type 2` | — | Виды `SCD`: не менять, перезаписать, хранить версии |
| PII | `PII` | — | Персональные данные, которые нельзя раскрывать |
| dbt Core | dbt Core | — | Открытая версия `dbt`: бесплатная, всю инфраструктуру ведёте вы |
| Studio IDE | Studio IDE | — | Среда разработки `dbt Platform` в браузере |
| dbt Catalog | dbt Catalog | — | Каталог проекта в `dbt Platform`: документация, `column-level lineage`, статус свежести |
| virtual environment | виртуальное окружение (`venv`) | — | Отдельная папка с пакетами Python для одного проекта |
| dbt init | `dbt init` | — | Команда, которая создаёт каркас проекта и `profiles.yml` |
| dbt debug | `dbt debug` | — | Команда проверки конфигурации и подключения к хранилищу |
| profiles.yml | `profiles.yml` | — | Файл подключений: хранилище, `schema`, `threads`, `target` |
| dbt_project.yml | `dbt_project.yml` | — | Главный файл проекта: имя, `profile`, папки, настройки `materialization` |
| threads | `threads` | — | Сколько запросов `dbt` отправляет в хранилище одновременно |
| Partner Connect | Partner Connect | — | Автоматическое подключение `dbt Platform` к Snowflake или Databricks |
| managed repository | управляемый репозиторий (`managed repository`) | — | Репозиторий внутри `dbt Platform`, без `pull request` |
| deploy key | `deploy key` | — | Ключ доступа к git-репозиторию, который выдаёт `dbt Platform` |
| masterdata | `masterdata` | — | Папка для общих измерений, которыми пользуются несколько `mart` |
| Write-Audit-Publish | `Write-Audit-Publish` (`WAP`) | — | Схема: собрать, проверить тестами, только потом выложить в рабочие таблицы |
| sources.yml | `sources.yml` | — | YAML-файл, где объявлены `source` проекта |
| loaded_at_field | `loaded_at_field` | — | Колонка со временем загрузки, по ней `dbt` считает `source freshness` |
| warn_after / error_after | `warn_after` / `error_after` | — | Пороги `freshness`: после первого `dbt` пишет предупреждение, после второго проверка падает |
| env_var | `env_var` | — | Функция Jinja, которая берёт значение из переменной среды |
| codegen | `codegen` | — | Пакет `dbt`, макрос `generate_source` создаёт заготовку `sources.yml` |
| dbt Copilot | dbt Copilot | — | ИИ-помощник в `dbt Platform`: пишет YAML, SQL и документацию |
| dbt seed | `dbt seed` | — | Команда, которая загружает CSV из папки `seeds/` в таблицы |
| source_status:fresher+ | `source_status:fresher+` | — | Выбор: `source` с новыми данными и всё, что от них зависит |
| config block | `config`-блок | — | Блок `{{ config(...) }}` в начале `.sql`-файла: настройки одной модели |
| ref | `ref()` | — | Функция Jinja: ссылка на модель, `seed` или `snapshot`. По ней `dbt` строит `DAG` и порядок сборки |
| compile / run | `compile` / `run` | — | Два шага: `dbt` превращает файл модели в чистый SQL (`target/compiled/`), потом оборачивает его в DDL (`target/run/`) |
| is_incremental | `is_incremental()` | — | Макрос: истинно на повторных запусках `incremental`-модели |
| unique_key | `unique_key` | — | Колонка, которая задаёт `grain` `incremental`-модели. По ней идут `merge` и `delete+insert` |
| incremental_predicates | `incremental_predicates` | — | Условия SQL, которые `dbt` добавляет в `merge`, чтобы не сканировать всю целевую таблицу |
| materialized view | `materialized view` | материализованное представление | Объект базы с сохранёнными данными, который обновляет платформа. Не путать с `view` |
| Python model | Python-модель | — | Функция `model(dbt, session)`, которая возвращает `dataframe` |
| dataframe | `dataframe` | датафрейм | Таблицеподобный объект: строки и колонки |
| modularity | модульность | — | Логика пишется один раз и используется повторно |
| graph operator | graph operator (`+`, `n+`, `@`, `*`) | — | Выбирает узлы по связям в `DAG` |
| set operator | set operator (union, intersection) | — | Пробел между селекторами — объединение, запятая — пересечение |
| selection method | `selection method` | — | Способ выбора узлов: `tag:`, `path:`, `config.materialized:` |
| YAML selector | `YAML selector` | — | Именованный селектор в `selectors.yml`, запускается `--selector` |
| row store / column store | row store / column store | — | Таблица хранится по строкам (OLTP) или по колонкам (OLAP) |
| mutable data | изменяемые данные | — | Строки источника обновляют на месте, прошлые значения не хранятся |
| dbt_valid_from / dbt_valid_to | `dbt_valid_from` / `dbt_valid_to` | — | Колонки снимка: с какого момента и до какого версия строки была активной. У активной версии `dbt_valid_to` равен `null` |
| dbt_scd_id / dbt_updated_at | `dbt_scd_id` / `dbt_updated_at` | — | Служебные колонки снимка: хеш для `merge` и время обновления |
| dbt_is_deleted | `dbt_is_deleted` | — | Флаг удалённой строки, появляется при `hard_deletes: new_record` |
| updated_at | `updated_at` | — | Колонка времени изменения для `timestamp` strategy |
| check_cols | `check_cols` | — | Колонки для `check` strategy: список или `all` |
| hash column | колонка с хешем (`hash_diff`) | — | Один хеш всех колонок строки, его считает ETL до `dbt` |
| hard delete | `hard delete` | жёсткое удаление | Строку физически удалили из источника |
| hard_deletes | `hard_deletes` | — | Настройка снимка: `ignore`, `invalidate`, `new_record` |
| left anti-join | `left anti-join` | — | Поиск строк, которые есть слева и нет справа |
| join fanout | дублирование строк при `join` (`fanout`) | — | Строки множатся, потому что справа несколько совпадений |
| point-in-time join | `join` на момент времени | — | Выбор версии строки снимка, которая была активна в нужную дату |
| change data capture | `CDC` (change data capture) | — | Захват каждого изменения из журнала транзакций базы |
| expression (Jinja) | выражение (`{{ ... }}`) | — | Jinja печатает его результат в скомпилированный SQL как строку |
| statement (Jinja) | оператор (`{% ... %}`) | — | Определяет макрос, переменную, `if` или `for`. Сам ничего не печатает |
| filter (Jinja) | фильтр | — | Меняет значение переменной через `\|`: `reverse`, `capitalize`, `trim` |
| whitespace control | управление пробелами | — | Знак `-` у скобки (`{%-`, `-%}`) убирает пробелы и переводы строк |
| assignment block | блок присваивания (`{% set x %} ... {% endset %}`) | — | Сохраняет в переменную весь текст внутри, вместе с кавычками |
| loop.last | `loop.last` | — | Переменная внутри `for`: истина только на последнем шаге |
| generate_schema_name | `generate_schema_name` | — | Встроенный макрос `dbt`, который решает, в какую схему положить `model`. Его можно переопределить |
| custom schema | `custom schema` | — | Схема из настройки `+schema`. По умолчанию `dbt` приклеивает её к `target schema` |
| target schema | `target schema` | — | Схема из `profile`, куда `dbt` кладёт `model` по умолчанию |
| this | `this` | — | Функция Jinja: полный адрес текущей `model` в базе (`database.schema.identifier`) |
| var | `var` | — | Функция Jinja: читает переменную проекта (`vars` в `dbt_project.yml` или `--vars`) |
| run_query | `run_query` | — | Функция Jinja: выполняет запрос и возвращает таблицу `agate` |
| execute | `execute` | — | Флаг Jinja: истина только при выполнении, ложь при разборе проекта |
| agate | `agate` | — | Python-библиотека таблиц, в ней `run_query` возвращает результат |
| packages.yml | `packages.yml` | — | Файл со списком пакетов проекта. Лежит рядом с `dbt_project.yml` |
| dbt package hub | `dbt package hub` | — | Каталог пакетов от dbt Labs и сообщества |
| dbt_utils | `dbt_utils` | — | Пакет макросов: `generate_surrogate_key`, `date_spine`, `pivot`, `union_relations` |
| dbt Project Evaluator | `dbt Project Evaluator` | — | Пакет, который проверяет проект на соответствие best practices |
| dbt_artifacts | `dbt_artifacts` | — | Пакет от Brooklyn Data: строит `mart` по метаданным запусков |
| dbt_expectations | `dbt_expectations` | — | Пакет `generic test`, вдохновлён Great Expectations |
| dbt run-operation | `dbt run-operation` | — | Команда запускает макрос напрямую, например макрос `codegen` |
| DRY | `DRY` | — | Don't Repeat Yourself: не повторяй один и тот же код |
| on-run-start / on-run-end | `on-run-start` / `on-run-end` | — | Хуки на весь запуск `dbt`, задаются в `dbt_project.yml` |
| run operation | `run-operation` | — | Команда `dbt run-operation`: запускает один макрос без моделей и тестов |
| results (Jinja) | `results` | — | Переменная в `on-run-end`: список результатов узлов запуска |
| invocation | запуск (`invocation`) | — | Один вызов команды `dbt`; у него свой `invocation_id` |
| transaction | транзакция | — | Набор шагов, которые фиксируются или откатываются вместе |
| masking policy | `masking policy` | политика маскирования | Правило хранилища: скрывает значения колонки от ролей без доступа |
| role (database) | роль (`role`) | — | Набор прав в хранилище, например в Snowflake |
| antipattern | антипаттерн | анти-паттерн | Решение, которое работает, но вредит проекту |
| failing rows | строки-нарушители | — | Строки, которые вернул запрос теста: любая такая строка означает сбой |
| error_if / warn_if | `error_if` / `warn_if` | — | Порог числа строк-нарушителей, после которого тест падает или даёт предупреждение (по умолчанию `>0`) |
| store_failures | `store_failures` | — | Флаг `--store-failures`: `dbt` сохраняет строки-нарушители в таблицу по одной на тест |
| indirect selection | indirect selection (`eager`, `cautious`, `buildable`) | — | Какие тесты `dbt test` берёт, когда выбрана только родительская `model` |
| given / expect | `given` / `expect` | — | Блоки `unit test`: заданные входные строки и ожидаемый результат |
| fixture | `fixture` | фикстура | Файл CSV или SQL с входными или ожидаемыми строками `unit test` |
| AAA (Arrange, Act, Assert) | `AAA` (`Arrange`, `Act`, `Assert`) | — | Схема теста: подготовить данные, выполнить код, сравнить с ожиданием |
| test-driven development | `TDD` | — | Сначала пишем тест, потом код, который его проходит |
| overrides (unit test) | `overrides` | — | Блок `unit test`, где подменяют `macro` (например `is_incremental`), `vars` и `env_vars` |
| dbt-utils / dbt-expectations | `dbt-utils` / `dbt-expectations` | — | Пакеты с готовыми `generic test` |
| dbt Catalog (formerly dbt Explorer) | `dbt Catalog` | каталог dbt | Интерфейс документации в `dbt Platform`: поиск, `lineage`, тесты, свежесть |
| documentation site (legacy docs) | классический сайт документации | — | Статический сайт, который строит `dbt docs generate` |
| dbt docs generate | `dbt docs generate` | — | Команда, которая собирает `manifest.json`, `catalog.json` и сайт |
| manifest.json / catalog.json | `manifest.json` / `catalog.json` | — | Карта проекта / метаданные колонок из хранилища |
| description | описание (`description`) | — | Текст в YAML для `model`, колонки, `source`, `seed` |
| description propagation | `description propagation` | — | Описание колонки переходит в нижестоящие `model`, где своего нет (`dbt Platform`) |
| meta | `meta` | — | Свободные поля в YAML или `config()`: владелец, контакты, наличие PII |
| lens | `lens` | — | Именованная точка входа для `lineage` в `dbt Catalog` |
| reader account | reader-аккаунт | — | Дешёвая лицензия `dbt Platform` только для просмотра |
| docs coverage | покрытие описаниями | — | Доля колонок и моделей с описанием |
| git workflow | git workflow | — | Правила веток команды: `feature branching` или `Gitflow` |
| feature branching | `feature branching` | — | Одна общая ветка `main`, фичи в отдельных ветках от неё |
| Gitflow | `Gitflow` | — | Две основные ветки, `develop` и `main`; даёт третью среду |
| state:modified+ | `state:modified+` | — | Выбор: изменённые узлы и всё, что от них зависит. Сравнение идёт с `manifest.json` прошлого запуска |
| defer | `--defer` | — | `ref()` на неизменённые модели читает таблицы из другой среды (prod) |
| manifest.json | `manifest.json` | — | Файл в `target/`: полное описание проекта после разбора |
| SQLFluff | SQLFluff | — | Линтер SQL |
| silent failure | тихий сбой | — | Job прошёл, но данные устарели или неверны |
| dbt Mesh | `dbt Mesh` | — | Набор функций `dbt` для обмена моделями между проектами |
| group | `group` | — | Логическая группа моделей (домен, команда). Не путать с группами прав в `dbt Platform` |
| access modifier | `access` (`private`, `protected`, `public`) | — | Уровень видимости модели для `ref` |
| project dependency | `dependencies.yml` | — | Файл в корне проекта: пакеты и другие проекты, на которые он ссылается |
| contract.enforced | `contract.enforced` | — | Настройка, при которой `dbt` сверяет колонки и типы модели с YAML |
| constraint | `constraint` | констрейнт | `primary key`, `foreign key`, `not null`, `unique`, `check` в описании колонки |
| deprecation_date | `deprecation_date` | — | Дата, после которой версию модели считают устаревшей |
| latest_version | `latest_version` | — | Версия, которую берёт `ref` без указания версии |
| job chaining | `job chaining` | — | Запуск `job` одного проекта после успешного `job` другого |
| cross-platform dbt Mesh | `cross-platform dbt Mesh` | — | `ref` на модель в другой платформе данных через каталог Iceberg |
| Apache Iceberg | Apache Iceberg | — | Открытый формат таблиц; на нём работает `cross-platform dbt Mesh` |
| MetricFlow | MetricFlow | — | Движок, который читает определения метрик и строит SQL запроса. Открытый код, есть в `dbt-core` |
| dbt Semantic Interfaces | dbt Semantic Interfaces | — | Стандарт, по которому описывают `semantic model` и метрики |
| semantic manifest | `semantic manifest` | — | JSON-файл `semantic_manifest.json`, который `dbt` собирает из YAML |
| Service Layer / Semantic Layer APIs | `Service Layer` / `Semantic Layer APIs` | — | Служба в `dbt Platform`: принимает запросы по API и отдаёт результат |
| OLAP cube | `OLAP`-куб | — | Заранее посчитанная структура для отчётов |
| metrics as code | `metrics as code` | — | Метрики описаны кодом в git, не в интерфейсе BI-инструмента |
| metric spaghetti | «метрики-спагетти» | — | Одна метрика по-разному посчитана в десятках мест |
| primary / foreign / unique / natural (entity type) | `primary`, `foreign`, `unique`, `natural` | — | Типы `entity`: уникальный ключ, ссылка на чужой ключ, ключ с `NULL`, бизнес-ключ |
| categorical / time (dimension type) | `categorical`, `time` | — | Типы `dimension`: набор значений и время |
| time_granularity | `time_granularity` | — | Самая мелкая единица времени у `time`-измерения. Крупнее можно взять при запросе |
| non_additive_dimension | `non_additive_dimension` | — | Измерение, по которому `measure` нельзя суммировать (остаток по времени) |
| simple / ratio / derived / cumulative / conversion | `simple`, `ratio`, `derived`, `cumulative`, `conversion` | — | Виды метрик |
| result caching / declarative caching | `result caching` / `declarative caching` | — | Два кэша: готовый ответ хранилища и заранее собранная таблица `saved query` |
| export | `export` | — | Настройка `saved query`: записать результат в таблицу или `view` |
| dbt sl | `dbt sl` | — | Команды `semantic layer` в `dbt Platform` CLI (`dbt sl query`) |
| mf | `mf` | — | Команда MetricFlow для открытого кода (`mf query`) |
| JDBC / GraphQL API | `JDBC` / `GraphQL` | — | Два API `semantic layer` |
