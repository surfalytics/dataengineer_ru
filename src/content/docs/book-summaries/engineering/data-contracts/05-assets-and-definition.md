---
title: "Data Contracts, глава 5: Компоненты контракта: data assets и описание контракта"
head:
  - tag: title
    content: "Data assets и спецификация data contract | Инжиниринг Данных"
description: "Конспект главы 5 Data Contracts на русском. Четыре компонента архитектуры, data assets, спецификация на JSON Schema и YAML, бизнес-логика, schema registry и каталог данных."
sidebar:
  order: 5
  label: "5. Компоненты контракта: data assets и описание контракта"
tags:
  - books
  - data-contracts
  - data-quality
---

**Главная мысль:** архитектура `data contract` состоит из четырёх компонентов. Эта глава разбирает первые два: `data assets` (где ставить контракт) и `contract definition` (как записать ожидания кодом и сверить их с реальными метаданными). Авторы советуют начать с `JSON Schema` и `YAML` и проверять схему в `CI/CD`.

## О чём глава

[Предыдущая глава](/book-summaries/engineering/data-contracts/04-intro-to-data-contracts/) объяснила, что такое `data contract`. Теперь книга показывает, из чего он собран. Здесь идут два первых компонента, а `detection` и `prevention` — в [главе 6](/book-summaries/engineering/data-contracts/06-detection-and-prevention/).

## Четыре компонента архитектуры

Сила `data contract` в том, что он объединяет команды и встраивается в инструменты на всех стадиях жизненного цикла данных. Из-за этого его трудно внедрить за пределами команды данных.

![Четыре компонента архитектуры data contract: data assets и contract definition разобраны в этой главе, detection и prevention в следующей](/assets/data-contracts/ch05-components.png)

- `Data assets`: аналитические и транзакционные базы, события, свои данные на сторонней платформе.
- `Contract definition`: спецификация, бизнес-логика, `schema registry` и каталог данных.
- `Detection`: семь способов поймать изменение, от `CDC` до `lineage`.
- `Prevention`: `CI/CD`, ревью данных в `version control`, алерты.

Полностью автоматическим `prevention` не сделать: многие проблемы качества растут из людей и процессов. Автоматизируют другое: вовремя сообщают нужным людям в привычном процессе разработки. Большинство компонентов уже есть в инфраструктуре.

## Data assets

`Data asset` — это набор данных, на который заключают контракт. Авторы разбирают четыре вида. Они совпадают с точками A–D схемы из главы 4.

### Аналитические базы

Здесь работают дата-инженеры: хранилища, озёра и `lakehouse`. Базы сканируют и агрегируют много данных, и от них ждут надёжности, а не быстрого ответа. Поэтому контракт тут полезен.

Раньше аналитической базой было классическое хранилище: предметно-ориентированное, интегрированное, неизменяемое и с историей во времени. Big data сломали эти допущения, а `Modern Data Stack` закрепил поломку: `ELT` почти не преобразует данные, а копирует как есть. Аналитическая база стала свалкой «на будущее», где нужное лежит как иголка в стоге сена. Команды заделывают это слоями `dbt`, но корень остаётся: источник меняет схему, и ломается всё, что построено поверх.

Марк видел это в HR-стартапе. Сначала базой пользовалась маленькая команда, а `upstream`-разработчики подчинялись одному менеджеру. Через два года команда данных удвоилась, база питала большинство дашбордов, а разработка разделилась на три команды. Ручные процессы не выдержали (см. [главу 3](/book-summaries/engineering/data-contracts/03-scaling-data-infrastructure/)), и бизнес получал неверные цифры.

Авторы считают такие сбои полезной проверкой: они показывают, совпадают ли данные с ожиданиями бизнеса. Чем больше зависимостей, тем больше граничных случаев замечают эксперты, например врач, который смотрит клинические данные. Сбой показывает, что неверно: трансформации, сбор данных или допущения `pipeline`. Контракт записывает бизнес-логику и проверяет её автоматически. Случаи с озёрами данных — в [главе 8](/book-summaries/engineering/data-contracts/08-case-studies/).

### Транзакционные базы

Здесь работают `software engineer`. Базы заточены под `CRUD`, `ACID` и третью нормальную форму и отвечают за доли секунды. В них лежат «снимки истины»: логи продукта и данные пользователей. Это лучшее место для контракта: самый ранний источник, который компания контролирует, а аналитические базы чаще всего лишь его копии. Но у разработки качество данных редко в приоритете, поэтому без инициативы самой разработки контракт отложат.

**Почему важна согласованность.** В `ACID` для контрактов важна согласованность (consistency). Мартин Клеппман пишет, что она зависит от инвариантов приложения, то есть условий, которые должны быть истинны для данных. База этого не гарантирует: плохие данные она запишет. Простые инварианты (внешний ключ, уникальность) база проверит, но в целом валидность определяет приложение.

Пример инварианта — вопрос «Кто такой клиент?»: компания с действующим контрактом, с любым контрактом в прошлом или без контракта, но с платежами? Контракт лучше всего держит такие ограничения, пока бизнес меняется.

Один случай из разговоров авторов с компаниями: десять лет приложение считало, что один пользователь — один клиент (B2C), и это было вшито в архитектуру, базы и документацию. Затем компания вышла в B2B, и пользователи стали переключаться между личным и корпоративным аккаунтом. Допущения десяти лет превратились в `data debt`: компания не могла правильно выставлять счета и теряла выручку. Контракты описали желаемое конечное состояние, нашли нарушения в базе, и их правили, пока они не исчезли.

**Сторонние данные на входе.** В транзакционную базу попадают и данные третьих сторон (точка A). Марк принимал данные сотрудников от клиентов: CSV, `SFTP` или API, с разным интервалом. От них зависели функции продукта. Пропадал файл, менялся интервал или формат, и инженеры вручную чинили данные и делали `backfill`. Навязать контракт крупному клиенту нельзя: нет рычагов. Но контракт работает между сырым `staging` и транзакционной базой. Он документирует способы поставки, не пускает плохие данные к пользователям и ведёт журнал нарушений, который бизнес покажет клиентам.

**Выгрузка обратно.** Другой шаблон проще и слабее: результаты `data product` возвращают из аналитической базы в транзакционную (точка F главы 4). Пример — `batch prediction` в ML. Контракт ставят между `OLAP` и `OLTP`, и он отвечает на вопросы: подходит ли формат, перезапишут ли новые данные старые, версионируют ли предсказания вместе с моделью, нет ли регуляторных требований.

### Event sourcing и потоки событий

Событийная архитектура (`EDA`) — тема целой книги, поэтому авторы берут две части: `event sourcing` и `event streams`. `Batch` — выбор по умолчанию: данные переливают из системы в систему с интервалом, например раз в сутки. Он не подходит, когда изменения нужны сразу или данных очень много (телеметрия). Тогда сложность `EDA` оправдана, а с ней приходят проблемы качества, которые в потоках острее:

- `race conditions`: конфликтующие записи перезаписывают друг друга, цели рассинхронизируются;
- отказоустойчивость: узел отключился, данные потерялись;
- `retention`: сколько хранить данные, чтобы не переполнить память;
- задержка (`latency`): какое окно времени допустимо.

| | `Event sourcing` | `Event streaming` |
|---|---|---|
| Идея | неизменяемый журнал, куда дописывают каждое событие | много данных за короткие интервалы (`windows`) |
| Примеры | правки профиля, корзина, статус доставки | телеметрия, биржевые сделки, клики |

Авторы советуют шаблон `publish-subscribe`, например на Apache Kafka: сервис публикует события, брокер буферизует их, подписчики читают. Режимы различаются тем, как используют брокер.

![Event sourcing: брокер хранит каждое событие. Event streaming: брокер хранит одно сводное значение на окно времени](/assets/data-contracts/ch05-event-patterns.png)

Неизменяемый журнал `event sourcing` позволяет восстановить базу и историю, если нижестоящая база упала. Разные `consumer` берут своё: аналитике нужна вся история (сколько в среднем ждёт отправка между шагами), приложению — только последнее событие (где посылка сейчас). Когда журнал каждого события невозможен (не хватит памяти или бюджета), применяют `windowing`: фиксируют сводное значение за интервал, например за секунду. Часть данных теряется, но тренды остаются. Команда `SRE` так считает здоровье сайта за последние 10 секунд.

Часто в одном стеке работают оба режима. Марк копировал транзакционную базу в аналитическую ежедневными пакетами. С ростом клиентов пакеты стали идти часами, задачи падали, а таблицу каждый раз заменяли целиком. Хуже всего, что `breaking change` попадали в аналитику и требовали часовых `backfill`: команда данных стояла днями. Тогда рассмотрели `event sourcing` через `CDC`: он даёт целостность транзакций и инкрементальные обновления вместо пакетов.

### Свои данные на чужой платформе

Контракт обычно нельзя навязать третьей стороне. Исключение: данные ваши и вы управляете моделью, а платформа чужая. Это CRM (HubSpot, Salesforce) и ERP (SAP). Они критичны для бизнеса и полны бизнес-логики без продуманной модели. Объекты данных в них менять можно, и их реплицируют в аналитику пакетами (точка D). Марк реплицировал Salesforce в BigQuery через Fivetran и строил отчёты, по которым перераспределяли сотрудников отдела работы с клиентами. Цель — оптимальное число рабочих часов на каждый доллар `ARR` (годовой регулярной выручки).

На такой источник `CI/CD` не поставить. Поэтому `prevention` сдвигается: мы не мешаем нарушению в источнике, а не пускаем его в целевую базу. Между `staging` и репликацией есть окно `prevention`.

![Поток data contract для своих данных на сторонней платформе: пакет попадает в staging, проверка контракта либо уведомляет владельца, либо пропускает данные в целевую базу](/assets/data-contracts/ch05-third-party-gate.png)

Окно `prevention` — это `staging` и проверка. В книге поток такой:

1. `Consumer` определяет ограничения и запрашивает контракт на `data asset`.
2. `Producer` подтверждает, что контракт выполним.
3. Контракт фиксируется как код, данные и контракты постоянно мониторят.
4. Пакеты репликации стоят в очереди.
5. Контракт не выполнен: владельцев уведомляют, и они идут по протоколу сбоя. Выполнен: данные обновляются для нижестоящих процессов.

В примере Марка неверные данные Salesforce за неделю (168 часов) доходили до отчётов и искажали решения о выручке. Без контракта такие ошибки молчат, пока эксперт не заметит странные цифры. Контракт ловит их в окне `prevention`.

## Contract definition

Теперь нужно записать ожидания кодом (спецификация), занести в неё бизнес-логику и сравнить с метаданными реальных активов через `schema registry` или каталог данных.

### Спецификация контракта

Практики часто спрашивают, какой стандарт спецификации выбрать. Авторы считают вопрос неверным: спецификация — инструмент, а не сам `data contract`. Это как спор о том, какую базу взять для `lakehouse`: важно то, что у вас есть и что подходит. Открытые спецификации есть, но не распространены, и многие компании пишут свои. Авторы ссылаются на комикс xkcd 927: советовать формат бесполезно. Своё они советуют строить на `JSON Schema` («декларативный язык для описания структуры и ограничений JSON») в паре с `YAML`. У `JSON Schema` большая экосистема валидаторов, а `JSON` и `YAML` конвертируются один в один.

Спецификация должна быть независимой от технологии, читаемой для человека, покрывать схему и семантику, версионироваться по semver и учитывать разнородность технологий (пример книги: в JavaScript типы обязательны, в Python нет).

Книга показывает спецификацию таблицы `object_images` музея. Мы разбираем её части на своём примере сделок.

**Управление контрактом.** Историю изменений частично даёт `git blame`, но на изменениях нужно строить автоматику. Поэтому в спецификации есть поля:

- `spec-version` — версия формата спецификации;
- `name` и `namespace` — вместе они дают уникальный идентификатор, а `namespace` работает как папка с набором контрактов;
- `dataAssetResourceName` — путь к источнику, например `s3://...`;
- `doc` — что контракт представляет;
- `owner` — кому писать при нарушении или вопросе.

```yaml
spec-version: 1.0.0
name: deals-contract
namespace: sales
dataAssetResourceName: duckdb://memory/deals
doc: Сделки из CRM. Одна строка — одна сделка.
owner: {name: Sales Ops, email: sales-ops@example.com}
```

**Схема данных.** Контроль схемы — вероятно, первый шаг компании: он защищает от самых очевидных и разрушительных изменений `upstream`. Стандартные типы `JSON Schema`: `string`, `number`, `integer`, `boolean`, `array`, `null`, `object`. Эти типы нужно сопоставить с типами вашего стандарта или взять готовые расширения для других языков, например Go и Rust. Полезны и `union`-типы: строка, где `null` допустим, перечисление (`enum`), вложенная структура.

**Семантика данных.** Потом компания добавляет ограничения на сами значения и условия «если одно, то другое». `JSON Schema` умеет это через композицию схем. Примеры книги: у `exhibit_id` доля `null` не выше 0,8, а время обновления не `null` и не позже сегодня.

Минимум спецификации — управление и схема. Для сложных систем добавляют `semantic enforcement`: ограничения на значения и их связи. Спецификацию с нуля авторы строят в [главе 7](/book-summaries/engineering/data-contracts/07-implementing-data-contracts/). `JSON Schema` они выбрали за то, что она показывает механизм, который можно перенести на любой будущий стандарт.

### Бизнес-логика

`Business logic` — это знание бизнес-функции и процедуры, на которых держится работа организации. У неё, как у данных, есть жизненный цикл. Логика постоянно меняется, а проблемы качества появляются, когда данные за ней не успевают.

![Жизненный цикл бизнес-логики: домен, инженеры, репликация, команда данных и снова домен](/assets/data-contracts/ch05-business-logic.png)

Цикл такой. Домен задаёт логику и процедуры. `Software engineer` кодируют шаги и время в транзакционной базе. Репликация везёт данные в аналитику, где трансформации восстанавливают логику. Команда данных анализирует и рекомендует бизнесу, как её менять.

Обычно эта логика живёт в головах: в лучшем случае она описана, чаще лежит в обрывках Slack и почты или известна одному человеку, который давно ушёл. Контракт не заменяет документацию процессов, но хранит критичную логику данных. Раздел управления контрактом даёт уникальный идентификатор, который связывает актив с его бизнес-логикой, а `YAML` в репозитории сохраняет историю изменений как код.

### Schema registry и каталог данных

Спецификация задаёт ожидаемое, а фактическое состояние берут из `schema registry` (упор на потоки) или каталога данных (упор на `batch`).

**Schema registry** помогает издателям и подписчикам держать совместимость активов, поэтому нужен для `event sourcing` и потоков. Confluent описывает Kafka Schema Registry как центральное хранилище схем топиков. Идея та же для AWS Kinesis с Glue Schema Registry. Схема проверки одна для любого инструмента.

![Проверка схемы в CI/CD: pull request запускает временную базу, схема из неё сравнивается с источником истины, при отличии слияние блокируется](/assets/data-contracts/ch05-schema-gate.png)

1. Разработчик открывает `pull request`, где меняется `data asset` под контрактом.
2. `CI/CD` запускает Docker-образ с базой.
3. В неё реплицируют часть данных, и оттуда читают схему.
4. Схему сравнивают с источником истины, например Kafka Schema Registry.
5. Совпали: тест пройден. Есть отличие: тест падает и блокирует слияние.

С каталогом процесс тот же: реплику из Docker сравнивают с метаданными каталога.

**Каталог данных** — центральный реестр метаданных: что и где лежит, что данные значат (глоссарий), как движутся (`lineage`), кто имеет доступ (`governance`). В 2024 году о каталогах много говорят: крупные вендоры открыли их исходный код. Databricks открыла Unity Catalog, Snowflake — Polaris Catalog. Подойдёт любой, если из него можно достать метаданные в `CI/CD`.

Каталог получает метаданные пакетно, поэтому контроль идёт по расписанию и на уровне всего актива. Поток обрабатывает события в реальном времени, и `schema registry` проверяет каждую запись. Поэтому авторы советуют использовать оба, если архитектура это оправдывает. Каталог становится важнее, когда вы проверяете не только схему: в нём лежат `lineage`, определения и политики. Он нужен для продвинутых случаев: защита `PII` по политикам, анализ влияния изменений по `lineage`, пороги профилирования (диапазоны, `regex`). Но идти надо по шагам: «ползти, ходить, бежать».

## Итоги главы

- Архитектура `data contract` из четырёх компонентов: `data assets`, `contract definition`, `detection`, `prevention`; в основном они переиспользуют существующую инфраструктуру.
- Аналитические базы стали свалками из-за `ELT`, а слои `dbt` ломаются при смене схемы источника.
- Транзакционная база — лучшее место для контракта, но разработка редко ставит качество данных в приоритет.
- Согласованность в `ACID` — свойство приложения, поэтому инварианты вроде «кто такой клиент» нужно записывать в контракт.
- Для событий авторы советуют `publish-subscribe`: `event sourcing` хранит каждое событие, `event streaming` — сводки по окнам.
- Для своих данных на чужой платформе `prevention` стоит между `staging` и целевой базой.
- Спецификация — инструмент, а не сам контракт. Авторы советуют `JSON Schema` с `YAML`, версию по semver и три части: управление, схема, семантика.
- `Schema registry` проверяет записи потока, каталог — актив пакетно. Лучше использовать оба.

## Ключевые термины

| Термин | Значение |
|---|---|
| `data asset` | набор данных, на который заключают `data contract` |
| `contract definition` | описание ожиданий: спецификация, бизнес-логика, сверка с метаданными |
| инвариант | условие, которое всегда должно быть истинным для данных |
| `event sourcing` | неизменяемый журнал всех событий |
| `event streaming` | поток большого объёма со сводками по окнам времени (`windowing`) |
| `publish-subscribe` | сервис публикует, брокер буферизует, подписчики читают |
| `schema registry` | сервис хранения и проверки схем потоков |
| каталог данных (`data catalog`) | реестр метаданных: схемы, смысл, `lineage`, доступ |
| `semantic enforcement` | проверка значений данных, а не только типов колонок |

## Что это значит на практике

- Начните с самого раннего источника под вашим контролем: чаще всего это транзакционная база приложения.
- Для CRM, ERP и сторонних данных поставьте проверку между `staging` и целевой базой и ведите журнал нарушений.
- Не спорьте о стандарте: возьмите `YAML` с `JSON Schema`, `owner` и `spec-version`.
- Добавьте в `CI/CD` сравнение схемы с `schema registry` или каталогом.
- Запишите инварианты бизнеса в контракт: от них зависят счета и отчёты.

## Практика в DuckDB

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку. Данные собираем сами, файлы не нужны.

### Шаг 1. Данные в staging

Пакетная загрузка скопировала сделки из CRM в `staging_deals`. Целевая таблица `deals` и карантин пусты.

```sql
-- Сделки, которые пакетная загрузка скопировала из CRM в staging. Целевая таблица deals пока пустая
CREATE TABLE staging_deals AS SELECT * FROM (VALUES
  (1, 'won',  12000.0, 'ann@example.com', DATE '2025-06-01'),
  (2, 'new',   5000.0, 'bob@example.com', NULL),
  (3, 'lost',   800.0, NULL,              DATE '2025-06-10'),
  (4, 'WON',   -300.0, 'ann@example.com', DATE '2025-06-12'),
  (5, 'won',  70000.0, 'cid@example.com', DATE '2027-01-01'),
  (5, 'new',    100.0, 'bob@example.com', NULL)
) t(deal_id, stage, amount_usd, owner_email, closed_at);
CREATE TABLE deals AS SELECT * FROM staging_deals WHERE false;
CREATE TABLE quarantine_deals AS SELECT * FROM staging_deals WHERE false;
```

### Шаг 2. Правила контракта и отчёт о нарушениях

Представление `violations` собирает нарушения: одна строка на нарушение.

```sql
-- Правила контракта: одна строка на нарушение
CREATE VIEW violations AS
SELECT 'stage вне списка' AS rule, deal_id FROM staging_deals WHERE stage NOT IN ('new', 'won', 'lost')
UNION ALL SELECT 'amount_usd меньше 0', deal_id FROM staging_deals WHERE amount_usd < 0
UNION ALL SELECT 'closed_at в будущем', deal_id FROM staging_deals WHERE closed_at > DATE '2025-06-30'
UNION ALL SELECT 'дубль deal_id', deal_id FROM staging_deals GROUP BY deal_id HAVING count(*) > 1;
```

```sql
SELECT rule, list(deal_id ORDER BY deal_id) AS deal_ids FROM violations GROUP BY rule ORDER BY rule;
```

```text
┌─────────────────────┬──────────┐
│        rule         │ deal_ids │
│       varchar       │ int32[]  │
├─────────────────────┼──────────┤
│ amount_usd меньше 0 │ [4]      │
│ closed_at в будущем │ [5]      │
│ stage вне списка    │ [4]      │
│ дубль deal_id       │ [5]      │
└─────────────────────┴──────────┘
```

Сделки 4 и 5 нарушают по два правила.

### Шаг 3. Ворота: пускаем чистое, блокируем плохое

```sql
INSERT INTO quarantine_deals SELECT * FROM staging_deals WHERE deal_id IN (SELECT deal_id FROM violations);
INSERT INTO deals SELECT * FROM staging_deals WHERE deal_id NOT IN (SELECT deal_id FROM violations);
SELECT (SELECT count(*) FROM deals) AS in_deals, (SELECT count(*) FROM quarantine_deals) AS in_quarantine;
```

```text
┌──────────┬───────────────┐
│ in_deals │ in_quarantine │
│  int64   │     int64     │
├──────────┼───────────────┤
│        3 │             3 │
└──────────┴───────────────┘
```

Три сделки ушли в `deals`, три в карантин.

### Задания

1. Доля `owner_email` со значением `NULL` в пакете не должна быть выше 0,3 (как `max_null_share` в спецификации). Посчитайте долю.

<details><summary>Решение</summary>

```sql
SELECT round(count(*) FILTER (WHERE owner_email IS NULL) / count(*), 2) AS null_share FROM staging_deals;
```

```text
┌────────────┐
│ null_share │
│   double   │
├────────────┤
│       0.17 │
└────────────┘
```

Доля 0,17 ниже порога 0,3, правило не срабатывает.

</details>

2. Сделайте так, чтобы весь пакет блокировался, если есть хотя бы одно нарушение (вместо карантина по строкам).

<details><summary>Решение</summary>

```sql
SELECT CASE WHEN count(*) = 0 THEN 'PROMOTE' ELSE 'BLOCK' END AS decision FROM violations;
```

```text
┌──────────┐
│ decision │
│ varchar  │
├──────────┤
│ BLOCK    │
└──────────┘
```

Нарушения есть, поэтому решение `BLOCK`. Выбор между «карантин строк» и «блок пакета» зависит от того, что страшнее для `consumer`: пропуск части данных или любая плохая строка.

</details>

### Контракт как YAML и проверка в Python

Скрипт проверяет саму спецификацию через `jsonschema`, а потом сверяет три таблицы: нормальную, с дрейфом схемы и с плохими значениями. Дату «сегодня» для `max: today` мы зафиксировали, чтобы вывод не менялся.

```python
import duckdb
import jsonschema
import yaml

AS_OF = "2025-06-30"  # «сегодня» для правила max: today. Фиксируем дату, чтобы вывод не менялся

SPEC = yaml.safe_load("""
spec-version: 1.0.0
name: deals-contract
namespace: sales
dataAssetResourceName: duckdb://memory/deals
doc: Сделки из CRM. Одна строка — одна сделка.
owner: {name: Sales Ops, email: sales-ops@example.com}
schema:
  deal_id:     {type: INTEGER, nullable: false, unique: true}
  stage:       {type: VARCHAR, nullable: false, enum: [new, won, lost]}
  amount_usd:  {type: DOUBLE,  nullable: false, min: 0}
  owner_email: {type: VARCHAR, nullable: true, max_null_share: 0.3}
  closed_at:   {type: DATE,    nullable: true, max: today}
""")

# Схема самой спецификации: управление контрактом + версия по semver
SPEC_SCHEMA = {
    "type": "object",
    "required": ["spec-version", "name", "namespace", "dataAssetResourceName", "doc", "owner", "schema"],
    "properties": {
        "spec-version": {"type": "string", "pattern": r"^\d+\.\d+\.\d+$"},
        "owner": {"type": "object", "required": ["name", "email"]},
    },
}


def check_spec(spec):
    return [e.message for e in jsonschema.Draft202012Validator(SPEC_SCHEMA).iter_errors(spec)]


def check_schema(con, table, spec):
    actual = dict(con.execute("SELECT column_name, data_type FROM information_schema.columns "
                              "WHERE table_name = ?", [table]).fetchall())
    out = []
    for col, rule in spec["schema"].items():
        if col not in actual:
            out.append(f"нет колонки {col}")
        elif actual[col] != rule["type"]:
            out.append(f"{col}: тип {actual[col]}, ожидали {rule['type']}")
    out += [f"лишняя колонка {c}" for c in actual if c not in spec["schema"]]
    return out


def check_semantics(con, table, spec):
    out = []
    total = con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
    for col, r in spec["schema"].items():
        rules = {}
        if r.get("nullable") is False:
            rules["NULL"] = f"{col} IS NULL"
        if "min" in r:
            rules[f"меньше {r['min']}"] = f"{col} < {r['min']}"
        if r.get("max") == "today":
            rules["позже сегодня"] = f"{col} > DATE '{AS_OF}'"
        if "enum" in r:
            vals = ", ".join(f"'{v}'" for v in r["enum"])
            rules["вне списка"] = f"{col} NOT IN ({vals})"
        for label, cond in rules.items():
            n = con.execute(f"SELECT count(*) FROM {table} WHERE {cond}").fetchone()[0]
            if n:
                out.append(f"{col}: {n} строк, {label}")
        if r.get("unique"):
            n = con.execute(f"SELECT count(*) - count(DISTINCT {col}) FROM {table}").fetchone()[0]
            if n:
                out.append(f"{col}: {n} дублей")
        if "max_null_share" in r:
            share = con.execute(f"SELECT count(*) FILTER (WHERE {col} IS NULL) / count(*) FROM {table}").fetchone()[0]
            if share > r["max_null_share"]:
                out.append(f"{col}: доля NULL {share:.2f} больше {r['max_null_share']}")
    return out


con = duckdb.connect()
con.execute("""CREATE TABLE deals_ok AS
SELECT deal_id, stage, CAST(amount_usd AS DOUBLE) AS amount_usd, owner_email, closed_at FROM (VALUES
  (1, 'won', 12000.0, 'ann@example.com', DATE '2025-06-01'),
  (2, 'new', 5000.0, 'bob@example.com', NULL),
  (3, 'lost', 800.0, NULL, DATE '2025-06-10'),
  (4, 'won', 2500.0, 'dan@example.com', DATE '2025-06-20')
) t(deal_id, stage, amount_usd, owner_email, closed_at)""")
# CRM поменял тип суммы на текст и добавил колонку
con.execute("CREATE TABLE deals_drift AS SELECT *, CAST(amount_usd AS VARCHAR) AS amount_usd2, 'EUR' AS currency FROM deals_ok")
con.execute("ALTER TABLE deals_drift DROP COLUMN amount_usd")
con.execute("ALTER TABLE deals_drift RENAME COLUMN amount_usd2 TO amount_usd")
# Схема та же, а значения плохие
con.execute("""CREATE TABLE deals_bad AS
SELECT deal_id, stage, CAST(amount_usd AS DOUBLE) AS amount_usd, owner_email, closed_at FROM (VALUES
  (1, 'won', 12000.0, 'ann@example.com', DATE '2025-06-01'),
  (2, 'WON', -300.0, NULL, DATE '2027-01-01'),
  (2, 'new', NULL, NULL, NULL)
) t(deal_id, stage, amount_usd, owner_email, closed_at)""")

print("спецификация:", check_spec(SPEC) or "OK")
print("без owner:   ", check_spec({k: v for k, v in SPEC.items() if k != "owner"}))
for table in ["deals_ok", "deals_drift", "deals_bad"]:
    problems = check_schema(con, table, SPEC) or check_semantics(con, table, SPEC)
    print(f"{table}: {'OK' if not problems else 'НАРУШЕНИЯ'}")
    for p in problems:
        print("  -", p)
```

```text
спецификация: OK
без owner:    ["'owner' is a required property"]
deals_ok: OK
deals_drift: НАРУШЕНИЯ
  - amount_usd: тип VARCHAR, ожидали DOUBLE
  - лишняя колонка currency
deals_bad: НАРУШЕНИЯ
  - deal_id: 1 дублей
  - stage: 1 строк, вне списка
  - amount_usd: 1 строк, NULL
  - amount_usd: 1 строк, меньше 0
  - owner_email: доля NULL 0.67 больше 0.3
  - closed_at: 1 строк, позже сегодня
```

Сначала схема, потом значения: если тип колонки не тот, проверять значения бессмысленно.

### Проверка схемы в CI

Временная база заменяет Docker, словарь `REGISTRY` играет роль `schema registry`. Каждый `pull request` применяет миграции и сравнивает схему с реестром.

```python
import duckdb

# Источник истины о схеме (роль Schema Registry или каталога данных)
REGISTRY = {"shipment_id": "BIGINT", "status": "VARCHAR", "updated_at": "TIMESTAMP"}
BASE_DDL = "CREATE TABLE shipments (shipment_id BIGINT, status VARCHAR, updated_at TIMESTAMP)"

PULL_REQUESTS = {
    "PR-101 правка комментария":          ([], {}),
    "PR-102 переименовать status в state": (["ALTER TABLE shipments RENAME COLUMN status TO state"], {}),
    "PR-103 shipment_id стал VARCHAR":     (["ALTER TABLE shipments ALTER shipment_id TYPE VARCHAR"], {}),
    "PR-104 новая колонка + реестр":       (["ALTER TABLE shipments ADD COLUMN carrier VARCHAR"], {"carrier": "VARCHAR"}),
    "PR-105 новая колонка без реестра":    (["ALTER TABLE shipments ADD COLUMN carrier VARCHAR"], {}),
}


def schema_after(migrations):
    """Шаги 2-3: поднимаем временную базу (в CI это Docker), применяем миграции, читаем схему."""
    con = duckdb.connect()
    con.execute(BASE_DDL)
    for sql in migrations:
        con.execute(sql)
    rows = con.execute("SELECT column_name, data_type FROM information_schema.columns "
                       "WHERE table_name = 'shipments' ORDER BY ordinal_position").fetchall()
    return dict(rows)


for name, (migrations, registry_update) in PULL_REQUESTS.items():
    expected = {**REGISTRY, **registry_update}   # реестр меняется в том же PR
    actual = schema_after(migrations)
    diff = [f"{c}: в реестре {expected.get(c, '—')}, в базе {actual.get(c, '—')}"
            for c in {**expected, **actual} if expected.get(c) != actual.get(c)]
    print(f"{name}: {'PASS' if not diff else 'FAIL, слияние заблокировано'}")
    for d in sorted(diff):
        print("  -", d)
```

```text
PR-101 правка комментария: PASS
PR-102 переименовать status в state: FAIL, слияние заблокировано
  - state: в реестре —, в базе VARCHAR
  - status: в реестре VARCHAR, в базе —
PR-103 shipment_id стал VARCHAR: FAIL, слияние заблокировано
  - shipment_id: в реестре BIGINT, в базе VARCHAR
PR-104 новая колонка + реестр: PASS
PR-105 новая колонка без реестра: FAIL, слияние заблокировано
  - carrier: в реестре —, в базе VARCHAR
```

Переименование и смена типа блокируют слияние. Новая колонка проходит, только если реестр обновлён в том же PR. Файлы: [ch05_spec_check.py](https://github.com/surfalytics/dataengineer_ru/blob/main/scripts/data-contracts-code/ch05_spec_check.py), [ch05_schema_gate.py](https://github.com/surfalytics/dataengineer_ru/blob/main/scripts/data-contracts-code/ch05_schema_gate.py), [ch05_staging_gate.sql](https://github.com/surfalytics/dataengineer_ru/blob/main/scripts/data-contracts-code/ch05_staging_gate.sql).

## Вопросы для самопроверки

1. Почему транзакционная база — лучшее место для первого контракта, и что этому мешает?
2. Чем `event sourcing` отличается от `event streaming`, и когда лучше второй?
3. Почему согласованность из ACID не отвечает на вопрос «кто такой клиент»?
4. Где проходит окно `prevention` для данных Salesforce и почему там нет `CI/CD`?
5. Почему спецификация не равна `data contract`?
6. Когда нужен `schema registry`, когда каталог данных, а когда оба?

Предыдущая: [Введение в data contracts](/book-summaries/engineering/data-contracts/04-intro-to-data-contracts/). Следующая: [Компоненты контракта: обнаружение и предотвращение](/book-summaries/engineering/data-contracts/06-detection-and-prevention/).
