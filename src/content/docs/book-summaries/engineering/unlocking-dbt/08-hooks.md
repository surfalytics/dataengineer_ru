---
title: "Unlocking dbt, глава 8: Hooks"
head:
  - tag: title
    content: "Hooks в dbt: pre-hook, post-hook, on-run-end | Инжиниринг Данных"
description: "Конспект главы 8 Unlocking dbt на русском. pre-hook и post-hook, on-run-start и on-run-end, транзакции, порядок выполнения, run-operation."
sidebar:
  order: 8
  label: "8. Hooks"
tags:
  - books
  - dbt
---

**Главная мысль:** `hook` запускает любой SQL там, где `SELECT` из `model` не подходит: сменить роль, повесить маску на колонку, записать лог. Такие команды удобны, но их легко превратить в антипаттерн. Перед каждым `hook` спросите себя: нет ли для этого другой возможности `dbt`.

## О чём глава

В [главе 7](/book-summaries/engineering/unlocking-dbt/07-jinja-macros-packages/) мы научились писать макросы (`macro`). Здесь макросы вызывают из `hook`. Глава отвечает на вопрос, как запустить служебный SQL до и после узлов, в начале и в конце запуска, а также отдельно от них.

- `pre-hook` и `post-hook` работают на уровне узла.
- `on-run-start` и `on-run-end` работают на уровне всего запуска.
- Транзакции и порядок выполнения решают, что произойдёт при ошибке.
- `dbt run-operation` запускает макрос без `model` и тестов.

![Виды hook в dbt: on-run-start, pre-hook, сборка узла, post-hook, on-run-end и отдельный run-operation](/assets/unlocking-dbt/ch08-hook-kinds.png)

*Схема показывает, где в запуске стоит каждый вид `hook`. `run-operation` в цепочку не входит: его запускают отдельной командой.*

Авторы выделяют три вида `hook`:

| Вид | Когда запускается |
|---|---|
| `pre-hook` / `post-hook` | до или после сборки отдельного узла: `model`, `seed`, `snapshot` |
| `on-run-start` / `on-run-end` | в самом начале или конце вызова `dbt` (`dbt run`, `dbt test`) |
| `run-operation` | по команде, запускает макрос независимо от узлов |

Сразу предупреждение авторов: `hook` позволяет выполнить любую SQL-команду, поэтому в нём легко сделать лишнее. Например, можно создать таблицу в `pre-hook`. Это антипаттерн: такой запрос лучше сделать отдельной `model` выше по графу. Другой частый пример: `pre-hook` с `truncate` перед `model`. Он не нужен, ведь `materialization` `table` и так пересоздаёт таблицу.

## Pre-hook и post-hook

`pre-hook` и `post-hook` — это настройки, которые запускают SQL до и после `seed`, `model` или `snapshot`. Задать их можно в блоке `config` файла `.sql` или в YAML. Для `seed` остаётся только YAML, потому что `seed` — это CSV-файл.

```sql
-- не запускается: модель dbt, её запускает ch08_run.py
{{
  config(
    pre_hook="Здесь SQL",
    post_hook="Здесь SQL"
  )
}}
select ...
```

Тот же `hook` на целую папку описывают в `dbt_project.yml`:

```yaml
models:
  my_first_dbt_project:
    marts:
      +pre-hook: "Здесь SQL"
      +post-hook: "Здесь SQL"
```

В `config` модели разделитель — подчёркивание (`pre_hook`), а в YAML — дефис (`+pre-hook`). Новички часто путают их.

Одна строка запускает одну команду. Но можно передать список команд или вызвать макрос, который вернёт SQL. У одной `model` бывают и `pre-hook`, и `post-hook` сразу.

> **Пояснение:** книга показывает примеры на Snowflake. Мы запускаем те же приёмы на DuckDB, где нет ролей и `masking policy`. Поэтому вместо смены роли мы меняем параметр сессии, а вместо маски ставим комментарий на колонку. Механика `hook` та же.

### Смена роли в pre-hook

Представьте проект, где данные делятся на два вида. Обычные данные: заказы, платежи, доставки. Чувствительные данные HR: они содержат PII и PHI (персональные и медицинские сведения). Роль `Transformer`, с которой работает `dbt`, не видит HR-данные. Есть отдельная роль `HR_Transformer`, но она видит только их.

Что можно сделать:

1. Дать роли `Transformer` доступ к HR-данным.
2. Завести отдельный проект `dbt` только для HR.
3. Добавить новую `target` с ролью `HR_Transformer`.
4. Строить HR-`model` в этом же проекте и менять роль через `pre-hook`.

Допустим, три первых способа не подходят. Остаётся четвёртый. Авторы предупреждают: у смены роли в `hook` есть ограничение. Например, этой ролью нельзя запустить тесты на `model`. Поэтому в реальной работе лучше выбрать один из первых трёх способов. Пример показывает возможности `pre-hook`, а не рекомендацию.

![Две части: pre-hook меняет роль перед HR-моделью, post-hook вешает маску на dim_employees, и роли видят данные по-разному](/assets/unlocking-dbt/ch08-roles-masking.png)

*Сверху `pre-hook` переключает роль. Снизу `post-hook` защищает колонки: HR-аналитик видит значения, остальные видят звёздочки.*

Для одной `model` команда стоит в её `config`:

```sql
-- не запускается: Snowflake, в DuckDB нет ролей
{{ config(pre_hook="use role HR_Transformer;") }}
select ...
```

После этой `model` `dbt` возвращается к роли, заданной в проекте. Если HR-`model` несколько, копировать `pre-hook` в каждую не стоит: если команда изменится, её придётся править в каждой из них. Лучше следовать принципу DRY и вынести `hook` в `dbt_project.yml` для папки `hr`.

```yaml
models:
  my_first_dbt_project:
    marts:
      hr:
        +pre-hook: "use role HR_Transformer;"
```

В нашем проекте на DuckDB тот же приём меняет часовой пояс сессии для всей папки `hr` (`set TimeZone = 'Europe/Moscow'`), а `model` `hr_session` читает его через `current_setting('TimeZone')`.

### Маскирование в post-hook с несколькими командами

Продолжим с HR-данными. После сборки нужно закрыть чувствительные поля от тех, у кого нет прав. Для этого в Snowflake есть `masking policy`. Допустим, политика `hr_sensitive_mask` уже создана: роль `HR_Analytics` видит значение, остальные роли видят `'**********'`. У вашей платформы может быть свой механизм маскирования, смотрите её документацию.

В таблице `dim_employees` три чувствительные колонки: `full_name`, `social_security_number`, `date_of_birth`. Чтобы показать несколько команд, авторы вешают политику на каждую колонку отдельной командой. Для этого в `post_hook` передают список.

```sql
-- не запускается: модель dbt, её запускает ch08_run.py
{{
  config(
    post_hook=[
      "comment on column {{ this }}.full_name is 'PII: скрывать от Analytics'",
      "comment on column {{ this }}.social_security_number is 'PII: скрывать от Analytics'",
      "comment on column {{ this }}.date_of_birth is 'PII: скрывать от Analytics'"
    ]
  )
}}
select ...
```

Это наш вариант для DuckDB: вместо `alter table ... set masking policy` три `comment on column`. Если команд много или логика длинная, её лучше убрать в макрос и вызвать из `hook`. Так код читается и сопровождается проще. Для Snowflake авторы советуют пакет `dbt_snow_mask`: он настраивает и обновляет политики. Прежде чем писать своё решение, поищите готовый пакет.

## On-run-start и on-run-end

`pre-hook` и `post-hook` привязаны к одной таблице или `view`. Но иногда нужно выполнить произвольный SQL в начале или в конце всего запуска. Для этого есть `on-run-start` и `on-run-end` в `dbt_project.yml`. Они срабатывают в командах `dbt seed`, `dbt run`, `dbt snapshot`, `dbt build`, `dbt test`, `dbt compile` и `dbt docs generate`.

Как и у `pre-hook`, в них можно передать SQL строкой или вернуть его из макроса. Авторы показывают два примера, которые работают вместе: `on-run-start` создаёт таблицу логов, а `on-run-end` пишет в неё результаты.

### Пример on-run-start

Макрос `create_logs_table` создаёт таблицу из шести колонок, если её ещё нет.

| Колонка | Что хранит |
|---|---|
| `invocation_id` | уникальный номер вызова команды `dbt` |
| `node_unique_id` | уникальное имя узла, например `model.my_first_dbt_project.fct_orders` |
| `node_type` | тип узла: `model`, `snapshot`, `seed`, `test` |
| `result_status` | результат: `pass`, `fail`, `success`, `error`, `skipped` |
| `started_at` | когда узел начал выполняться |
| `completed_at` | когда узел закончил |

```sql
-- не запускается: макрос dbt, его вызывает ch08_run.py
{% macro create_logs_table(table_name) %}
    create table if not exists {{ target.database }}.{{ target.schema }}.{{ table_name }} (
        invocation_id string,
        node_unique_id string,
        node_type string,
        result_status string,
        started_at timestamp,
        completed_at timestamp
    )
{% endmacro %}
```

Макрос принимает имя таблицы. `run_query` ему не нужен: макрос только возвращает SQL, а выполняет его `dbt`. В `dbt_project.yml` макрос стоит в кавычках, потому что настройка ждёт строку, а `dbt` подставит в неё готовый SQL. Список в примере выбран ради удобства: позже в него легко добавить ещё `hook`.

```yaml
on-run-start: ["{{ create_logs_table('dbt_logs') }}"]
```

После этого каждый запуск начинается с записи в консоли вроде `Running 1 on-run-start hook`. Она появляется до первого `seed` или `model`.

### Пример on-run-end

Теперь нужны данные для таблицы. `invocation_id` доступен как функция Jinja в любом месте проекта. Остальное лежит в специальной переменной `results`, которая есть только в `on-run-end`. Она содержит для каждого узла запуска время компиляции и выполнения, `node_unique_id`, сообщения лога и результат. Полный состав смотрите в артефакте `run_results.json` в папке `target`. Можно и напечатать `results` функцией `{{ log() }}`.

Макрос `insert_log_records` проходит по `results` циклом. Каждый элемент — это объект `RunResult` одного узла.

```sql
-- не запускается: макрос dbt, его вызывает ch08_run.py
{% macro insert_log_records(table_name) %}
    {% for result in results %}
        {% set query %}
            insert into {{ target.database }}.{{ target.schema }}.{{ table_name }}
            values (
                '{{ invocation_id }}', '{{ result.node.unique_id }}',
                '{{ result.node.resource_type }}', '{{ result.status }}',
                {% if result.timing | length > 1 %}
                '{{ result.timing[1].started_at }}', '{{ result.timing[1].completed_at }}'
                {% else %} null, null {% endif %}
            )
        {% endset %}
        {% do run_query(query) %}
    {% endfor %}
{% endmacro %}
```

Здесь два тонких места. Первое: в `timing` лежат два интервала. Индекс 0 — это компиляция узла, индекс 1 — его выполнение. Нам нужно выполнение, поэтому берём индекс 1. Условие `if` защищает от пустого `timing`, иначе будет ошибка. Второе: каждый `insert` выполняется внутри макроса через `run_query`, и макрос не возвращает SQL. Значит, `on-run-end` в `dbt_project.yml` только запускает макрос. Такой приём удобен, когда нужно выполнить серию похожих, но разных команд.

```yaml
on-run-start: ["{{ create_logs_table('dbt_logs') }}"]
on-run-end: ["{{ insert_log_records('dbt_logs') }}"]
```

![Лог запуска: on-run-start создаёт dbt_logs, on-run-end проходит по results и вставляет строку на каждый узел](/assets/unlocking-dbt/ch08-run-log.png)

*Схема показывает, как таблица `dbt_logs` получает строки. Упавший узел тоже попадает в `results`.*

По словам авторов, у упавших узлов (`result_status = 'error'`) время будет пустым: так работает условие с `timing`. На нашем запуске на DuckDB у упавшей `model` время оказалось заполнено, потому что `timing` у неё не пуст. Условие всё равно нужно оставить.

В реальном проекте такое логирование часто нужно только в production. Для этого оба `hook` оборачивают в проверку `target.name == 'prod'`. Если ваша боевая `target` называется иначе, поменяйте имя.

```yaml
on-run-start: ["{% if target.name == 'prod' %}{{ create_logs_table('dbt_logs') }}{% endif %}"]
on-run-end: ["{% if target.name == 'prod' %}{{ insert_log_records('dbt_logs') }}{% endif %}"]
```

## Дополнительные детали про hook

Когда `hook` в проекте много, нужно знать про транзакции и про порядок.

### Транзакции

Транзакция — это набор шагов, которые фиксируются или откатываются вместе: всё или ничего. Адаптеры вроде Redshift и PostgreSQL позволяют выбрать, где выполнять `pre-hook` и `post-hook`: в одной транзакции с `model` или в отдельной. По умолчанию адаптеры с транзакциями запускают их в той же транзакции, что и саму модель.

Если `hook` нужно вынести, есть два одинаковых по смыслу способа: словарь с ключом `transaction: False` или готовые макросы `before_begin` и `after_commit`.

```sql
-- не запускается: модель dbt, её запускает ch08_run.py
{{
  config(
    pre_hook={"sql": "Здесь SQL", "transaction": False},
    post_hook={"sql": "Здесь SQL", "transaction": False}
  )
}}
select ...
```

Ту же настройку можно положить в `dbt_project.yml`: тогда ключи `sql` и `transaction: false` стоят под `+pre-hook` и `+post-hook`. Документация `dbt` просит не использовать этот синтаксис с адаптерами без транзакций по умолчанию: Snowflake, Databricks/Spark и BigQuery.

> **Пояснение:** в нашем запуске на DuckDB `pre-hook` из YAML откатывается вместе с упавшей `model`, потому что выполняется в её транзакции. Поэтому у `broken` мы поставили `"transaction": False`: запись этого `pre-hook` в таблице `hook_trace` сохраняется.

### Порядок выполнения

Порядок такой: сначала `on-run-start`, затем для каждого узла `pre-hook` из YAML, `pre-hook` из `config` узла, сборка узла, `post-hook` из YAML, `post-hook` из `config`, а в конце `on-run-end`.

![Порядок hook: on-run-start, pre-hook из YAML, pre-hook из config, сборка узла, post-hook из YAML, post-hook из config, on-run-end](/assets/unlocking-dbt/ch08-hook-order.png)

*Схема показывает порядок шагов. Красный блок: если узел упал, `post-hook` не запускаются, а `on-run-end` всё равно запускается.*

Неожиданно, что `hook` из YAML идут раньше `hook` из `config` модели: у обычных настроек приоритет обратный, `config` модели сильнее YAML. Причина в том, что YAML разбирается раньше узлов. Наш запуск это подтверждает: `YAML`, затем `model config`, и так для `pre-hook` и для `post-hook`.

Особый случай — `post-hook`. Если узел упал, `post-hook` для него не запустится. Зато `on-run-end` запускается и при ошибках. Поэтому логирование результатов мы построили на `on-run-end`: в `post-hook` записей об ошибках никогда не было бы.

Пакеты тоже могут приносить свои `hook`. Обычно `hook` установленного пакета идёт раньше `hook` вашего проекта, если они на одном уровне. Например, глобальный `on-run-start` пакета выполнится раньше вашего. Подробности смотрите в документации пакета.

## Run operation

Все предыдущие виды `hook` работают внутри запуска `dbt run`, `dbt snapshot` или `dbt test`. Команда `dbt run-operation` запускает макрос сам по себе, без узлов. Авторы использовали её, чтобы копировать данные из production в личные базы разработчиков, делать клоны баз и так далее. Это разовые или редкие задачи, которым не место в сборке `model`. В сообществе много готовых примеров.

Чаще всего `run-operation` применяют вместе с пакетом `codegen` (его мы видели в главе 7). Чтобы получить заготовку YAML для `fct_orders` из [главы 5](/book-summaries/engineering/unlocking-dbt/05-models/), добавьте `codegen` в `packages.yml`, выполните `dbt deps` и вызовите макрос:

```bash
dbt run-operation generate_model_yaml --args '{"model_names": ["fct_orders"]}'
```

В консоли появится YAML: `version`, `models`, имя `model`, пустые `description` и список колонок. `dbt` только выполнил макрос и напечатал результат. Команда не запускает `model`, тесты и даже `on-run` `hook`. Мы проверили это на DuckDB: после `run-operation` количество строк в `dbt_logs` и `hook_trace` не изменилось.

## Итоги главы

- `hook` запускает служебный SQL, который не подходит под `model`, `test` или настройку.
- `pre-hook` и `post-hook` работают на уровне узла, а `on-run-start` и `on-run-end` на уровне запуска.
- В `config` модели пишут `pre_hook`, в YAML — `+pre-hook`; для `seed` доступен только YAML.
- Один `hook` может запускать список команд или результат макроса.
- Для одной папки `hook` лучше задавать в `dbt_project.yml`, а не копировать в каждую `model`.
- Переменная `results` доступна только в `on-run-end`; через неё в таблицу пишут статусы узлов.
- Логирование нужно ставить на `on-run-end`, ведь `post-hook` не запускается после ошибки узла.
- На адаптерах с транзакциями `hook` по умолчанию выполняются в транзакции `model`; это можно отключить.
- `hook` из YAML идёт раньше `hook` из `config` модели, а `hook` пакетов раньше ваших.
- `dbt run-operation` запускает макрос отдельно от `model`, тестов и `on-run` `hook`.
- Не используйте `hook` для создания таблиц и `truncate`: для этого есть `model` и `materialization`.

## Ключевые термины

| Термин | Значение |
|---|---|
| `hook` | SQL-команда, которую `dbt` запускает до или после узла или всего запуска |
| `pre-hook` / `post-hook` | `hook` до и после сборки `model`, `seed` или `snapshot` |
| `on-run-start` / `on-run-end` | `hook` в начале и в конце вызова `dbt` |
| `run-operation` | команда, которая запускает один макрос без узлов |
| `results` | список результатов узлов, доступен в `on-run-end` |
| транзакция | набор шагов, которые фиксируются или откатываются вместе |
| `masking policy` | правило хранилища, скрывающее значения колонки от ролей без доступа |
| антипаттерн | решение, которое работает, но вредит проекту |

## Что это значит на практике

- Сначала спросите, нет ли у `dbt` готовой возможности: `model`, `test`, `materialization`, `contract`. Только потом пишите `hook`.
- Если команд больше двух-трёх, уберите SQL в макрос и вызывайте его из `hook`.
- Журнал запусков стройте на `on-run-end`, а не на `post-hook`. Тогда в нём есть и ошибки.
- Не ждите, что роль из `pre-hook` пройдёт тесты `model`: проверьте это до выбора такого решения.
- Прежде чем писать свой `hook`, поищите пакет: для масок в Snowflake есть `dbt_snow_mask`.
- Логирование в таблицу включайте только для `prod`: в разработке такой подробный журнал обычно не нужен.

## Практика в DuckDB

Мы запускаем главу на DuckDB, потому что Snowflake не нужен для механики `hook`. Проект лежит в [`scripts/unlocking-dbt-code/ch08_hooks/`](https://github.com/surfalytics/dataengineer_ru/tree/main/scripts/unlocking-dbt-code/ch08_hooks), скрипт `ch08_run.py` запускает его через `dbtRunner` и печатает только строки, которые не меняются от запуска к запуску. Скрипт делает три запуска `run`: в `dev`, в `prod` и в `prod` с падающей `model`, а потом `run-operation`.

```bash
python3 scripts/unlocking-dbt-code/ch08_run.py
```

```text
-- dbt run (target dev)
dim_employees: success
hr_session: success
traced_model: success
-- порядок хуков
1. on-run-start
2. pre-hook: YAML
3. pre-hook: model config
4. post-hook: YAML
5. post-hook: model config
6. on-run-end
-- таблица dbt_logs в dev: 0 шт.
-- параметр сессии из pre-hook: Europe/Moscow
-- комментарии к колонкам из post-hook
('date_of_birth', 'PII: скрывать от Analytics')
('full_name', 'PII: скрывать от Analytics')
('social_security_number', 'PII: скрывать от Analytics')
-- dbt run (target prod)
dim_employees: success
hr_session: success
traced_model: success
-- dbt run --select tag:fails (target prod)
broken: error
-- порядок хуков при падении модели
1. on-run-start
2. pre-hook: broken, вне транзакции
3. on-run-end
-- dbt_logs
('model.ch08_hooks.broken', 'error', True)
('model.ch08_hooks.dim_employees', 'success', True)
('model.ch08_hooks.hr_session', 'success', True)
('model.ch08_hooks.traced_model', 'success', True)
-- запусков в dbt_logs: 2
-- run-operation: строк в dev_dim_employees: 2
-- run-operation не запускает on-run хуки: True
```

Что видно в выводе:

- порядок `hook` совпадает со схемой выше;
- в `dev` таблицы `dbt_logs` нет: `hook` защищены проверкой `prod`;
- `pre-hook` из папки `hr` поменял параметр сессии;
- при падении `model` нет `post-hook`, но `on-run-end` записал строку со статусом `error`.

Дальше проверим идею лога чистым SQL. Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку.

### Шаг 1. Создаём лог и таблицу сотрудников

```sql
CREATE TABLE dbt_logs AS
SELECT * FROM (VALUES
    ('run-1', 'model.shop.stg_orders', 'model', 'success', TIMESTAMP '2026-01-10 03:00:01', TIMESTAMP '2026-01-10 03:00:04'),
    ('run-1', 'model.shop.fct_orders', 'model', 'success', TIMESTAMP '2026-01-10 03:00:04', TIMESTAMP '2026-01-10 03:00:12'),
    ('run-1', 'test.shop.unique_fct_orders_id', 'test', 'pass', TIMESTAMP '2026-01-10 03:00:12', TIMESTAMP '2026-01-10 03:00:13'),
    ('run-2', 'model.shop.stg_orders', 'model', 'success', TIMESTAMP '2026-01-11 03:00:01', TIMESTAMP '2026-01-11 03:00:03'),
    ('run-2', 'model.shop.fct_orders', 'model', 'error', NULL, NULL),
    ('run-2', 'test.shop.unique_fct_orders_id', 'test', 'skipped', NULL, NULL)
) t(invocation_id, node_unique_id, node_type, result_status, started_at, completed_at);

CREATE TABLE dim_employees AS
SELECT * FROM (VALUES
    (1, 'Анна Иванова', '111-22-3333', DATE '1990-04-12', 'Data'),
    (2, 'Борис Смирнов', '222-33-4444', DATE '1985-09-30', 'Finance')
) t(employee_id, full_name, social_security_number, date_of_birth, department);
```

### Шаг 2. Проверяем

```sql
SELECT invocation_id, result_status, count(*) AS nodes
FROM dbt_logs
GROUP BY ALL
ORDER BY invocation_id, result_status;
```

```text
┌───────────────┬───────────────┬───────┐
│ invocation_id │ result_status │ nodes │
│    varchar    │    varchar    │ int64 │
├───────────────┼───────────────┼───────┤
│ run-1         │ pass          │     1 │
│ run-1         │ success       │     2 │
│ run-2         │ error         │     1 │
│ run-2         │ skipped       │     1 │
│ run-2         │ success       │     1 │
└───────────────┴───────────────┴───────┘
```

### Задания

**1. Найдите упавший узел.** Какая `model` упала и в каком запуске?

<details><summary>Решение</summary>

```sql
SELECT invocation_id, node_unique_id
FROM dbt_logs
WHERE result_status = 'error';
```

```text
┌───────────────┬───────────────────────┐
│ invocation_id │    node_unique_id     │
│    varchar    │        varchar        │
├───────────────┼───────────────────────┤
│ run-2         │ model.shop.fct_orders │
└───────────────┴───────────────────────┘
```

Это `fct_orders` из `run-2`. Тест после неё получил статус `skipped`.

</details>

**2. Самая долгая `model`.** Найдите `model` с самым большим временем выполнения среди узлов с известным временем.

<details><summary>Решение</summary>

```sql
SELECT node_unique_id,
       date_diff('second', started_at, completed_at) AS seconds
FROM dbt_logs
WHERE node_type = 'model' AND started_at IS NOT NULL
ORDER BY seconds DESC
LIMIT 1;
```

```text
┌───────────────────────┬─────────┐
│    node_unique_id     │ seconds │
│        varchar        │  int64  │
├───────────────────────┼─────────┤
│ model.shop.fct_orders │       8 │
└───────────────────────┴─────────┘
```

Фильтр `started_at IS NOT NULL` убирает упавший узел без времени.

</details>

**3. Маска вручную.** DuckDB не умеет `masking policy`. Сделайте `view`, которое скрывает три колонки PII.

<details><summary>Решение</summary>

```sql
CREATE VIEW dim_employees_masked AS
SELECT employee_id,
       '**********' AS full_name,
       '**********' AS social_security_number,
       '**********' AS date_of_birth,
       department
FROM dim_employees;

SELECT * FROM dim_employees_masked ORDER BY employee_id;
```

```text
┌─────────────┬────────────┬────────────────────────┬───────────────┬────────────┐
│ employee_id │ full_name  │ social_security_number │ date_of_birth │ department │
│    int32    │  varchar   │        varchar         │    varchar    │  varchar   │
├─────────────┼────────────┼────────────────────────┼───────────────┼────────────┤
│           1 │ ********** │ **********             │ **********    │ Data       │
│           2 │ ********** │ **********             │ **********    │ Finance    │
└─────────────┴────────────┴────────────────────────┴───────────────┴────────────┘
```

В Snowflake политика сама решает по роли, кто что видит. Здесь маска постоянная.

</details>

## Вопросы для самопроверки

1. Почему создание таблицы в `pre-hook` считается антипаттерном и что делать вместо этого?
2. Чем `pre-hook` в `config` модели отличается от `+pre-hook` в YAML по синтаксису и по порядку выполнения?
3. Почему лог ошибок строят на `on-run-end`, а не на `post-hook`?
4. Зачем в макросе `insert_log_records` берут `timing[1]`, а не `timing[0]`, и зачем проверка на пустой `timing`?
5. Когда стоит вынести `hook` в отдельную транзакцию и на каких адаптерах это нельзя?
6. Что делает `dbt run-operation` и чего он не запускает?

Предыдущая: [Jinja, макросы и пакеты](/book-summaries/engineering/unlocking-dbt/07-jinja-macros-packages/). Следующая: [Тесты](/book-summaries/engineering/unlocking-dbt/09-tests/).
