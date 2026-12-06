---
title: "Unlocking dbt, глава 9: Тесты"
head:
  - tag: title
    content: "Тесты dbt: generic, singular и unit test | Инжиниринг Данных"
description: "Конспект главы 9 Unlocking dbt на русском. Singular и generic test, severity, store_failures, пакеты dbt-utils и dbt-expectations, unit test с given и expect."
sidebar:
  order: 9
  label: "9. Тесты"
tags:
  - books
  - dbt
  - data-quality
---

**Главная мысль:** тест в `dbt` — это запрос, который возвращает плохие строки. Нет строк — тест прошёл. Тесты данных проверяют результат сборки, а `unit test` проверяет логику SQL на заданных строках. Писать их нужно вместе с `model`, а не после.

## О чём глава

В [главе 8](/book-summaries/engineering/unlocking-dbt/08-hooks/) мы запускали SQL до и после `model`, а теперь проверяем сами данные и код. Глава отвечает на вопрос: как узнать о поломке раньше, чем о ней напишут пользователи.

- зачем нужны тесты и какими они бывают;
- `singular test` и `generic test`, четыре готовых теста;
- настройка в YAML, `severity`, выбор тестов, сохранение сбоев;
- пакеты с тестами и советы авторов;
- `unit test`: схема `Arrange, Act, Assert`, `given`, `expect`, `overrides`.

![Виды тестов dbt: data test (singular и generic) и unit test](/assets/unlocking-dbt/ch09-test-kinds.png)

Схему удобно читать слева направо: команда `dbt test` запускает два вида проверок. Тесты данных смотрят на то, что получилось после сборки, а `unit test` — на SQL на заданных строках.

## Зачем запускать тесты

Авторы начинают с типичной беды. Проект долго готовили, выкатили в production, а данные уже полны ошибок, и о них сообщают пользователи. Доверие потеряно. Раньше качество проверяли вручную до выката, но для аналитики это плохо: код и источники постоянно меняются, а проверка надёжна только на момент последнего запуска. `dbt` встраивает тесты в сборку `model`, поэтому о сбое узнаёт инженер, а не конечный пользователь.

Авторы называют четыре выгоды:

- Уверенность в коде: он работает и выдерживает реальные данные.
- Контроль со временем: схемы и источники меняются, а регулярные тесты ловят регрессии.
- Доверие потребителей: аналитики видят, что платформе можно верить.
- Документация: описанные тесты помогают новым людям и поощряют вклад в код.

Хороший тест, по словам Неда Бэтчелдера, обладает пятью свойствами.

| Свойство | Что значит |
|---|---|
| Automated | Запускается без усилий и повторяется. Он часть самого процесса, а не проверка «после» |
| Fast | Медленные тесты инженеры перестают запускать |
| Reliable | Его вердикту верят, поэтому отладка идёт быстро |
| Informative | Сообщение или строки подсказывают причину сбоя |
| Focused | Один тест проверяет одно допущение |

## Виды тестов в dbt

Тест в `dbt` — это утверждение о `model` и других ресурсах проекта. Команда `dbt test` выполняет их все и показывает, что прошло, а что упало. Тестов данных два вида:

- `singular test` — SQL-запрос, который возвращает строки-нарушители;
- `generic test` — запрос с параметрами, который можно применять много раз.

С версии 1.8 появился ещё и `unit test`. Авторы разбирают его отдельно, в конце главы.

### Singular test

`singular test` — самый простой вид. Это файл `.sql` в папке `tests/` с одним `SELECT`. Если запрос вернул хотя бы одну строку, тест упал. А название объясняется просто: он решает одну задачу.

Пример из книги: в таблице продаж цена не может быть меньше нуля. Тест выбирает строки с `price < 0`: пустой результат значит успех, любые строки значат сбой. Ниже наш тест из проекта главы. Он сверяет сумму `order_totals` с суммой продаж:

```sql
-- не запускается: модель dbt, её запускает ch09_run.py
{{ config(error_if='>10') }}

select
    (select sum(revenue) from {{ ref('order_totals') }}) as totals_revenue,
    (select sum(price) from {{ ref('stg_sales') }}) as sales_revenue
where totals_revenue <> sales_revenue
```

Такой тест пишут как `model`: можно использовать Jinja, `ref()` и `source()`. Но он живёт только в `tests/` и не материализуется. Если вы пишете одну и ту же структуру снова и снова, меняя только колонку или таблицу, тест уже не singular. Значит, его пора сделать generic.

### Generic test

`generic test` — это параметризованный запрос. Он оформляется блоком `{% test %}`...`{% endtest %}`. Имя теста задаёт этот блок, а не имя файла, как у других ресурсов. Аргументы нужно использовать в запросе через фигурные скобки Jinja. К тому же всё, что вы узнали о Jinja в [главе 7](/book-summaries/engineering/unlocking-dbt/07-jinja-macros-packages/), работает и здесь.

```sql
-- не запускается: модель dbt, её запускает ch09_run.py
{% test not_negative(model, column_name) %}
select {{ column_name }}
from {{ model }}
where {{ column_name }} < 0
{% endtest %}
```

Если тест проверяет значения колонки, у него должны быть как минимум два стандартных аргумента: `model` и `column_name`. Их `dbt` подставляет сам, когда вы подключаете тест в YAML. Остальные аргументы нужно задавать явно. Зато один `not_negative` заменяет много singular test для цен, налогов, числа покупателей и прочих величин.

Есть и отличие в запуске. Singular test выполняется сам, а generic test надо подключить в YAML-файле: `sources.yml` для источников и `schema.yml` для `model`.

## Готовые тесты

В `dbt` встроено четыре `generic test`. Они нужны почти всем.

| Тест | Что проверяет | Замечание |
|---|---|---|
| `unique` | В колонке нет повторов | Часто ставят на первичный ключ |
| `not_null` | В колонке нет `NULL` | Защита от пропусков в данных |
| `accepted_values` | Значения только из заданного списка | Например, статусы заказа |
| `relationships` | Каждое значение есть в родительской таблице | Ссылочная целостность. На больших таблицах дорогой, ставьте только где нужно |

## Настройка тестов

Generic test подключают в YAML-файлах свойств. Это можно делать для `model`, `source`, `seed` и `snapshot`. Singular test этого не требует. Ниже фрагмент нашего `models/schema.yml`, который повторяет пример из книги про таблицу продаж:

```yaml
models:
  - name: stg_sales
    columns:
      - name: sales_id
        data_tests:
          - unique
          - not_null
      - name: status
        data_tests:
          - accepted_values:
              arguments:
                values: [placed, shipped, completed, returned]
              config:
                severity: warn
      - name: price
        data_tests:
          - not_negative
      - name: customer_id
        data_tests:
          - relationships:
              arguments:
                to: ref('customers')
                field: customer_id
              config:
                warn_if: ">0"
                error_if: ">5"
```

Разберём колонки.

- `sales_id` — первичный ключ. Он проверяется на уникальность и `NULL`.
- `status` проверяется списком допустимых значений.
- `price` проверяет наш `not_negative`.
- `customer_id` — внешний ключ. `relationships` через `ref()` смотрит, что каждый клиент есть в таблице клиентов.

Тестов на колонку можно ставить сколько угодно. Авторы настойчиво советуют пользоваться ими: это одно из главных преимуществ `dbt`.

> **Пояснение:** в книге аргументы `accepted_values` и `relationships` стоят прямо под именем теста. В `dbt` 1.12 они лежат в `arguments:`, а ключ для тестов называется `data_tests`. Так мы и пишем в своём проекте.

### Уровни настройки

Тесты поддерживают `model`, `source`, `seed` и `snapshot`. Для каждого из четырёх тест можно поставить на весь ресурс (у источника — на таблицу) или на отдельную колонку. Формат почти одинаков, различаются только верхние ключи. При этом следите за отступами: ошибка в них ломает YAML.

![Где в YAML ставят тесты: models, sources, seeds, snapshots](/assets/unlocking-dbt/ch09-test-levels.png)

На схеме четыре вида ресурсов ведут к одному ключу `data_tests`. Singular test стоит отдельно: у него нет YAML, это файл в `tests/`.

## Серьёзность теста: severity

По умолчанию любая строка-нарушитель роняет тест. Обычно так и нужно. Но иногда надо получить только предупреждение или терпеть небольшое число ошибок. Для этого есть три настройки.

| Настройка | Значение | По умолчанию |
|---|---|---|
| `severity` | `error` останавливает сборку, `warn` пишет сообщение в лог, и сборка идёт дальше | `error` |
| `error_if` | Порог числа строк, после которого будет ошибка. Например, `>10` | `>0` |
| `warn_if` | Порог числа строк, после которого будет предупреждение. Например, `>5` | `>0` |

![Как число строк-нарушителей превращается в pass, warn или error](/assets/unlocking-dbt/ch09-severity-flow.png)

Схема показывает, что вердикт зависит от числа строк. `severity: warn` просто понижает ошибку до предупреждения.

Настройки задают на трёх уровнях:

- у `generic test`: блок `config` под именем теста в YAML (как выше);
- у `singular test`: блок `config` в начале SQL (как в нашем примере с `error_if='>10'`);
- на уровне проекта в `dbt_project.yml`: для всего проекта, папок и пакетов.

```yaml
data_tests:
  +severity: warn
  <package_name>:
    +error_if: ">10"
```

Здесь все тесты проекта по умолчанию дают только предупреждение, а для тестов одного пакета ошибка наступает, если строк-нарушителей больше десяти. Совет авторов: новичкам хватает поведения по умолчанию, а настраивать `severity` стоит, когда нужен более тонкий контроль. Частый случай — тесты в `sources.yml`. Исправить проблему в чужой системе вы часто не можете, но хотите о ней знать, поэтому ставят `warn`.

## Запуск тестов

Команда `dbt test` запускает все тесты проекта. Их также выполняет `dbt build`. Для выбора работает тот же синтаксис, что и в других командах: `--select`, `--exclude`, `--selector` и `--defer`. Подробнее о них в [главе 5](/book-summaries/engineering/unlocking-dbt/05-models/).

У тестов есть особенность: их можно выбрать не только прямо (по имени, тегу, свойствам), но и косвенно. Если выбранная `model` — родитель теста, тест тоже запускается. Это называется indirect selection. У него три режима:

| Режим | Какие тесты запускает |
|---|---|
| `eager` (по умолчанию) | Все тесты выбранных родителей, даже если они зависят и от других `model`. Если какой-то родитель ещё не построен, будет ошибка |
| `cautious` | Только тесты, у которых выбраны все родители |
| `buildable` | Как `cautious`, но запускает и тесты, которые ссылаются только на выбранные узлы и их прямых предков. Пример: тест сверяет итоги агрегата с итогами модели, из которой он построен |

Примеры выбора:

```bash
dbt test --select customers                        # тесты одной model
dbt test --select stg_customers+                   # ниже по графу
dbt test --select +stg_customers                   # выше по графу
dbt test --select tag:Sales                        # по тегу
dbt test --select config.materialized:table        # по материализации
dbt test --select stg_sales --indirect-selection cautious
```

В нашем проекте у `stg_sales` шесть тестов. В режиме `eager` `dbt ls` показывает все шесть, а в `cautious` остаётся четыре: пропадают `relationships` (второй родитель, `customers`, не выбран) и singular test (он ссылается ещё и на `order_totals`).

## Просмотр сбоев

Без настроек причину сбоя ищут в debug-логах: там виден выполненный SQL и ошибка. Если запуск шёл в job в `dbt Platform`, смотреть тоже нужно в логах. Есть второй путь: флаг `--store-failures`. Он создаёт в базе отдельную схему и по одной таблице на каждый тест со строками-нарушителями. Одной общей таблицы нет, потому что у разных тестов разные колонки.

Таблицы не хранят историю: при каждом запуске их очищают и заполняют заново. Поэтому это инструмент для разбора сбоя, а не для отслеживания качества со временем. Для истории нужны другие решения, например `snapshot` из [главы 6](/book-summaries/engineering/unlocking-dbt/06-snapshots/).

Включить сохранение можно на любом уровне, от всего проекта до одного теста (по умолчанию `false`):

```yaml
data_tests:
  +store_failures: true
```

В книге ещё есть вариант `{{ config(store_failures = true) }}` в SQL и `config:` в YAML-блоке теста. Мы запустили все тесты нашего проекта с `--store-failures`.

```text
-- dbt test --select test_type:generic test_type:singular
accepted_values_stg_sales_status__placed__shipped__completed__returned: warn (строк с ошибкой: 1)
assert_order_totals_match_sales: pass
not_negative_stg_sales_price: fail (строк с ошибкой: 1)
not_null_customers_customer_id: pass
not_null_stg_sales_sales_id: pass
relationships_stg_sales_customer_id__customer_id__ref_customers_: warn (строк с ошибкой: 1)
unique_customers_customer_id: pass
unique_order_totals_order_id: pass
unique_stg_sales_sales_id: pass
```

Тест `not_negative` упал, потому что у нас есть возврат с ценой `-10`. Два других сбоя понижены до `warn`: статус `refunded` не из списка, а клиента `99` нет в таблице. Теперь смотрим, какие таблицы со строками создал `dbt`.

```text
-- таблицы --store-failures, в которых есть строки
accepted_values_stg_sales: строк 1
not_negative_stg_sales_price: строк 1
relationships_stg_sales: строк 1
-- строки теста not_negative
-10.0
```

## Пакеты с тестами

Четыре встроенных теста — это лишь начало. Прежде чем писать свои, авторы советуют посмотреть два пакета.

`dbt-utils` делает и поддерживает `dbt Labs`, и, по мнению авторов, им должен пользоваться каждый. На момент написания книги в нём 16 `generic test`:

| Группа | Тесты |
|---|---|
| Сравнение таблиц | `equal_rowcount`, `fewer_rows_than`, `equality`, `cardinality_equality` |
| Условия на значения | `expression_is_true`, `accepted_range`, `not_accepted_values`, `sequential_values`, `mutually_exclusive_ranges` |
| Колонка не пустая | `at_least_one`, `not_constant`, `not_empty_string`, `not_null_proportion` |
| Ключи и свежесть | `unique_combination_of_columns`, `relationships_where` (связь с фильтром), `recency` (данные не старше срока) |

Кроме того, пакет позволяет выполнять тесты по группам: проверка выполняется отдельно для каждой группы строк. Некоторые правила без групп не записать, а другие по группам дают более точный результат.

`dbt-expectations` вдохновлён Python-пакетом Great Expectations. Его создала Calogica, а сейчас поддерживает Metaplane. Тестов в нём гораздо больше: форма таблицы, пропуски, уникальные значения и типы, множества и диапазоны, поиск по строкам, агрегаты, несколько колонок, распределения. Мы не запускали эти пакеты: им нужен `dbt deps` и доступ к hub. Так подключают `dbt-utils`:

```yaml
# packages.yml: пакет ставится командой dbt deps
packages:
  - package: dbt-labs/dbt_utils
    version: [">=1.1.0", "<2.0.0"]

# schema.yml: тест из пакета
models:
  - name: stg_sales
    columns:
      - name: price
        data_tests:
          - dbt_utils.accepted_range:
              arguments:
                min_value: 0
```

Свои тесты нужны, когда есть требования, присущие только вашему бизнесу. Остальное, скорее всего, уже написано, а искать пакеты стоит на hub.getdbt.com и в Slack-сообществе `dbt`.

### Другие пакеты

Ещё несколько полезных пакетов, о которых говорит документация `dbt`:

- `dbt_meta_testing` проверяет, что у `model` есть обязательные тесты;
- `dbt_dataquality` собирает результаты `source freshness` и тестов (только Snowflake);
- `dbt-audit-helper` сравнивает данные при аудите;
- `dbt-coverage` показывает, где нет документации и тестов;
- `dbt-checkpoint` добавляет проверки в pre-commit;
- `dbt-project-evaluator` сверяет проект с лучшими практиками `dbt Labs`.

Всё, что поддерживает не `dbt Labs`, нужно сначала оценить: эти пакеты могут отставать от обновлений `dbt`. Если нашли ошибку, авторы советуют исправить её и отправить `pull request`.

## Рекомендации авторов

1. Начинайте с `generic test`, а `singular test` пишите только когда нужна одноразовая проверка. Generic пишется один раз, и в нём меньше повторов.
2. Сначала ищите готовое в `dbt-utils` и `dbt-expectations`. Не стоит тратить время на то, что уже есть.
3. Пишите тесты вместе с `model`, а не потом. Это `test-driven development` для `dbt`: добавляя что-то в `sources.yml` или `schema.yml`, заодно записывайте допущения о данных.
4. Тестируйте источники. Так вы проверяете допущения о сырых данных до того, как поверх них появятся слои `model`. Ставьте `warn`, чтобы источник не останавливал сборку, но регулярно смотрите на результат и сообщайте владельцам данных. Авторы часто видят обратное: команда прячет чужие ошибки в хитрой логике SQL. Лучше услышать об ошибке рано и договориться с производителем данных.

## Unit test

Тесты данных проверяют данные после преобразований. `unit test` в `dbt` 1.8 проверяет саму логику SQL на заданных статических входах. Это ближе к обычной разработке ПО, где части кода проверяют по отдельности.

Вы задаёте входные строки `model` и ожидаемый результат, а потом проверяете, что SQL даёт именно его. Так можно разбирать сложные `JOIN`, `CASE`, оконные функции и вычисления без запуска на всём хранилище. Авторы выделяют пять выгод:

- ошибку в SQL ловят рано, до того как она попала в зависимые `model`;
- несколько строк обрабатываются заметно быстрее, чем большая таблица;
- при рефакторинге `unit test` страхует: изменения не ломают логику;
- проблема локализуется в конкретном куске логики, а не во всей `model`;
- можно работать по `TDD`: сначала тест с нужным результатом, потом SQL.

### Схема AAA

Структура `unit test` повторяет известный шаблон `Arrange, Act, Assert`.

![Схема unit test: given, выполнение SQL, expect и сравнение](/assets/unlocking-dbt/ch09-unit-aaa.png)

Схема читается слева направо. `given` готовит данные, `dbt` выполняет SQL, а результат сравнивают с `expect`.

- **Arrange.** Блок `given`. В нём вы задаёте строки для всего, на что `model` ссылается через `ref()` или `source()`.
- **Act.** Вы запускаете `dbt test`. `dbt` компилирует SQL `model`, но вместо реальных таблиц подставляет ваши строки, а потом выполняет запрос.
- **Assert.** Блок `expect` содержит строки, которые вы ждёте. Если результат совпал точно, тест прошёл. При любом расхождении он падает.

### Пример

В книге пример построен на `fct_revenue_orders`, `incremental`-модели, которая считает выручку по заказу и соединяет её с деталями заказа. Сначала подменяют `is_incremental` на `false`, и тест проверяет основную логику без фильтра по `UpdatedAt`. При этом заказ без позиций выпадает из результата из-за внутреннего `JOIN`. Мы взяли свою `model` `order_totals`, которая делит заказы на `large`, `medium` и `small` по сумме:

```sql
-- не запускается: модель dbt, её запускает ch09_run.py
select
    order_id,
    sum(price) as revenue,
    case
        when sum(price) >= 70 then 'large'
        when sum(price) >= 30 then 'medium'
        else 'small'
    end as size_band
from {{ ref('stg_sales') }}
group by order_id
```

Тест проверяет граничные значения: ровно 70, ровно 30 и чуть меньше 30.

```yaml
unit_tests:
  - name: order_totals_size_band_boundaries
    model: order_totals
    given:
      - input: ref('stg_sales')
        rows:
          - {order_id: 1, price: 50.0}
          - {order_id: 1, price: 20.0}   # ровно 70: large
          - {order_id: 2, price: 30.0}   # ровно 30: medium
          - {order_id: 3, price: 29.99}  # чуть меньше 30: small
    expect:
      rows:
        - {order_id: 1, revenue: 70.0, size_band: large}
        - {order_id: 2, revenue: 30.0, size_band: medium}
        - {order_id: 3, revenue: 29.99, size_band: small}
```

> **Пояснение:** `unit test` приводит заданные строки к типам колонок input-`model`. В первой версии у нас сумма `29.99` округлялась до `30`, и тест падал с `diff`. Мы привели `price` к `decimal(10, 2)` в `stg_sales`, и тест прошёл.

### Когда писать unit test

Авторы советуют применять их выборочно. Они нужны, где логика сложна:

- `CASE WHEN` с множеством веток;
- вычисления с датами, регулярными выражениями, формулами;
- оконные функции с их разбиением и сортировкой;
- любая бизнес-логика, которая не сводится к простой выборке или агрегату.

Ещё обязательны граничные случаи: `NULL` там, где его не ждут, нули в делителе, границы диапазонов дат. Если у `model` была история багов, `unit test` не даст им вернуться. Особое внимание уделяйте важным `model`: на них опираются многие зависимые процессы, из них берут данные важные `exposure`, или к ним привязаны договорные обязательства по данным. Перед большим рефакторингом сначала напишите тесты.

Для простых преобразований вроде `select * from source` или `sum()` по одной колонке `unit test` почти ничего не даёт. Ошибки там идут из входных данных, а это забота тестов данных. Кроме того, поддержка тестов неполная: были ограничения для `materialized_view`, рекурсивных CTE и запросов вроде `SHOW TABLES`, которым нужна живая база. Актуальный список смотрите в документации.

### Заданные и ожидаемые данные

Входные и ожидаемые строки задают в одном из трёх форматов:

| Формат | Как выглядит | Когда подходит |
|---|---|---|
| `dict` (по умолчанию) | Строки как список словарей: `{id: 1, value: 100}` | Короткие данные прямо в YAML |
| `csv` | Строка CSV в YAML или внешний файл `fixture` (часто `tests/unit/fixtures`) | Данных много, хочется читать таблицей |
| `sql` | Запрос `SELECT ... UNION ALL ...` в YAML или во внешнем `.sql` | Сложные или шаблонные данные |

Чем сложнее данные, тем чаще выбирают `csv` и `sql` с отдельными файлами: YAML остаётся компактным. В нашем проекте второй `unit test` использует `csv`:

```yaml
  - name: order_totals_negative_revenue_is_small
    model: order_totals
    given:
      - input: ref('stg_sales')
        format: csv
        rows: |
          order_id,price
          7,-10.0
          7,4.0
    expect:
      format: csv
      rows: |
        order_id,revenue,size_band
        7,-6.0,small
```

### Overrides

Блок `overrides` подменяет окружение теста. Чаще всего подменяют `macro`: это нужно для `incremental`-моделей. Чтобы проверить основную логику, как при `full refresh`, ставят `is_incremental: false`. Чтобы проверить код внутри `{% if is_incremental() %}`, ставят `true`. Тогда в `given` нужно задать и текущее состояние целевой таблицы `{{ this }}`, а в `expect` указать только новые или изменённые строки.

```yaml
overrides:
  macros:
    is_incremental: false
```

Кроме `macro`, можно задавать значения переменных проекта (`vars`, ключ из `dbt_project.yml`) и переменных окружения (`env_vars`). Так проверяют поведение при разных настройках.

### Запуск и результат

Unit test запускает всё та же `dbt test`, только с другими селекторами.

```bash
dbt test --select test_type:unit                       # все unit test проекта
dbt test --select "order_totals,test_type:unit"        # unit test одной model
dbt test --select order_totals_size_band_boundaries    # один тест по имени
```

Обычная `dbt test --select order_totals` запустит все тесты этой `model`, и данных, и `unit test`. Если фактические строки совпали с `expect`, тест прошёл. Иначе он падает и выдаёт diff. Строки, которых не должно быть, отмечены плюсом, потерянные строки отмечены минусом, а изменившиеся значения показаны построчно. Так видно, где логика разошлась с ожиданием. Наши два `unit test` проходят:

```text
-- dbt test --select test_type:unit
order_totals_negative_revenue_is_small: pass
order_totals_size_band_boundaries: pass
```

## Итоги главы

- Ручные проверки перед выкатом ненадёжны, потому что код и источники постоянно меняются. Автоматические тесты в сборке дают надёжность.
- Хороший тест автоматический, быстрый, надёжный, информативный и сфокусированный.
- Тест `dbt` возвращает строки-нарушители: ноль строк значит успех.
- `singular test` — файл в `tests/` для одной задачи. `generic test` с параметрами `model` и `column_name` заменяет много одинаковых проверок.
- Встроено четыре `generic test`: `unique`, `not_null`, `accepted_values` и `relationships`. Последний дорог на больших таблицах.
- `severity`, `error_if` и `warn_if` задают, что делать при сбое. Для тестов источников часто ставят `warn`.
- `--store-failures` сохраняет строки-нарушители в таблицы. Истории они не хранят.
- Режимы `eager`, `cautious` и `buildable` определяют, какие тесты выбрать вместе с родителями.
- Перед своими тестами смотрите `dbt-utils` и `dbt-expectations`. Тесты пишите вместе с `model` и проверяйте источники.
- `unit test` проверяет SQL-логику на `given` и `expect`. Применяйте его для сложной логики и граничных случаев, а не для `select *`.

## Ключевые термины

| Термин | Значение |
|---|---|
| `data test` | Проверка данных после сборки `model` |
| `generic test` | Готовый переиспользуемый тест с аргументами: `unique`, `not_null`, `accepted_values`, `relationships` |
| `singular test` | Тест как отдельный SQL-файл: запрос возвращает строки, которые нарушают правило |
| `unit test` | Проверка логики `model` на заданных строках, не на реальных данных |
| `severity` | Что делает тест при сбое: `warn` или `error` (`warn_if`, `error_if`) |
| `store_failures` | Флаг `--store-failures`: строки-нарушители сохраняются в таблицы |
| indirect selection | Выбор тестов через родителей: `eager`, `cautious`, `buildable` |
| `given` / `expect` | Заданные входные строки и ожидаемый результат `unit test` |
| `fixture` | Файл CSV или SQL с данными для `unit test` |
| `overrides` | Подмена `macro`, `vars` и `env_vars` в `unit test` |
| `AAA` | Схема теста: `Arrange`, `Act`, `Assert` |
| `TDD` | Сначала тест, потом код |

## Что это значит на практике

- Ставьте `unique` и `not_null` на каждый первичный ключ сразу при создании `model`.
- Начинайте с тестов на `source`: так вы узнаёте о проблеме выше по потоку. Ставьте `warn` и пишите владельцам данных.
- Если одна проверка повторяется дважды, переделайте её в `generic test` и подключайте через YAML.
- `relationships` проверяйте выборочно. На больших таблицах он дорогой.
- В CI запускайте `dbt build`: он выполняет и тесты. Для сбоев включайте `--store-failures` и смотрите таблицы-нарушители.
- Для `unit test` выбирайте логику, где легко ошибиться: границы `CASE`, окна, деление. Простые выборки не тестируйте.
- Пишите тесты вместе с `model`. Описание тестов ещё и служит документацией, о ней мы поговорим в [главе 10](/book-summaries/engineering/unlocking-dbt/10-documentation/).

## Практика в DuckDB

Тест в `dbt` — запрос, который возвращает плохие строки. Это обычный SQL, поэтому идею можно повторить без `dbt`. Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку. Полный проект с `dbt` лежит в `scripts/unlocking-dbt-code/ch09_tests/`, запускает его `ch09_run.py`.

### Шаг 1. Создаём данные

```sql
create table customers as
select * from (values (1, 'Анна'), (2, 'Борис'), (3, 'Вера')) t(customer_id, name);

create table sales as
select * from (values
    (1, 100, 'placed',    50.0, 1),
    (2, 100, 'shipped',   30.0, 1),
    (3, 101, 'completed', 20.0, 2),
    (4, 101, 'returned', -10.0, 2),
    (5, 102, 'refunded',  15.0, 3),
    (6, 103, 'placed',    40.0, 99)
) t(sales_id, order_id, status, price, customer_id);
```

### Шаг 2. Четыре готовых теста руками

Каждый запрос считает строки-нарушители. Ноль значит `pass`.

```sql
select 'not_negative(price)' as test, count(*) as bad_rows
from sales where price < 0
union all
select 'accepted_values(status)', count(*)
from sales where status not in ('placed', 'shipped', 'completed', 'returned')
union all
select 'relationships(customer_id)', count(*)
from sales s
left join customers c using (customer_id)
where c.customer_id is null
union all
select 'unique(sales_id)', count(*)
from (select sales_id from sales group by sales_id having count(*) > 1)
order by test;
```

```text
┌────────────────────────────┬──────────┐
│            test            │ bad_rows │
│          varchar           │  int64   │
├────────────────────────────┼──────────┤
│ accepted_values(status)    │        1 │
│ not_negative(price)        │        1 │
│ relationships(customer_id) │        1 │
│ unique(sales_id)           │        0 │
└────────────────────────────┴──────────┘
```

### Задания

**Задание 1.** Добавьте колонку `verdict`: `error`, если строк больше 5, `warn`, если больше 0, иначе `pass`. Проверки: `not_negative`, `accepted_values` и `relationships`.

<details><summary>Решение</summary>

```sql
with checks as (
    select 'not_negative(price)' as test, count(*) as bad_rows
    from sales where price < 0
    union all
    select 'accepted_values(status)', count(*)
    from sales where status not in ('placed', 'shipped', 'completed', 'returned')
    union all
    select 'relationships(customer_id)', count(*)
    from sales s left join customers c using (customer_id)
    where c.customer_id is null
)
select test, bad_rows,
       case when bad_rows > 5 then 'error'
            when bad_rows > 0 then 'warn'
            else 'pass' end as verdict
from checks
order by test;
```

```text
┌────────────────────────────┬──────────┬─────────┐
│            test            │ bad_rows │ verdict │
│          varchar           │  int64   │ varchar │
├────────────────────────────┼──────────┼─────────┤
│ accepted_values(status)    │        1 │ warn    │
│ not_negative(price)        │        1 │ warn    │
│ relationships(customer_id) │        1 │ warn    │
└────────────────────────────┴──────────┴─────────┘
```

Ровно так `warn_if` и `error_if` превращают число строк в вердикт. Порог `> 5` не достигнут, поэтому все три теста дают `warn`.
</details>

**Задание 2.** Проверьте клиентов только для заказов со статусом `placed`. Это идея `relationships_where` из `dbt-utils`.

<details><summary>Решение</summary>

```sql
select s.sales_id, s.customer_id
from sales s
left join customers c using (customer_id)
where s.status = 'placed' and c.customer_id is null;
```

```text
┌──────────┬─────────────┐
│ sales_id │ customer_id │
│  int32   │    int32    │
├──────────┼─────────────┤
│        6 │          99 │
└──────────┴─────────────┘
```

Остался только заказ `6`: клиента `99` нет в таблице. Фильтр по `status` убирает остальные строки.
</details>

**Задание 3.** Напишите `unit test` руками. Задайте строки `given`, посчитайте `size_band` и сравните с `expected` через `except`. Пустой результат значит, что тест прошёл.

<details><summary>Решение</summary>

```sql
with given as (
    select * from (values (1, 50.0), (1, 20.0), (2, 30.0), (3, 29.99)) t(order_id, price)
),
actual as (
    select order_id,
           sum(price) as revenue,
           case when sum(price) >= 70 then 'large'
                when sum(price) >= 30 then 'medium'
                else 'small' end as size_band
    from given
    group by order_id
),
expected as (
    select * from (values (1, 70.0, 'large'), (2, 30.0, 'medium'), (3, 29.99, 'small'))
    t(order_id, revenue, size_band)
)
select * from (select * from actual except select * from expected)
union all
select * from (select * from expected except select * from actual);
```

```text
┌──────────┬───────────────┬───────────┐
│ order_id │    revenue    │ size_band │
│  int32   │ decimal(38,2) │  varchar  │
├──────────┴───────────────┴───────────┤
│                0 rows                │
└──────────────────────────────────────┘
```

Два `except` ищут расхождения в обе стороны: лишние строки в `actual` и потерянные. Ноль строк значит совпадение. Ту же работу делает `dbt` в `unit test`.
</details>

## Вопросы для самопроверки

1. Почему тест `dbt` строится вокруг запроса, который возвращает плохие строки? Что тогда значит пустой результат?
2. Когда `singular test` лучше превратить в `generic test`? Какие два аргумента нужны, если тест проверяет колонку?
3. Как `warn_if`, `error_if` и `severity` вместе определяют итог теста? Почему тесты `source` часто ставят на `warn`?
4. Чем отличаются режимы `eager` и `cautious`? Почему при `--select stg_sales` в `cautious` не запустился `relationships`?
5. Почему `--store-failures` не подходит для отслеживания качества во времени?
6. Для каких `model` `unit test` полезен, а для каких почти бесполезен? Чем он отличается от `data test`?

Предыдущая: [Hooks](/book-summaries/engineering/unlocking-dbt/08-hooks/). Следующая: [Документация](/book-summaries/engineering/unlocking-dbt/10-documentation/).
