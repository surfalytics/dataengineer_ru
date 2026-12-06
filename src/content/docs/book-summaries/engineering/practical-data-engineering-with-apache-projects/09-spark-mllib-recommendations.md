---
title: "Practical Data Engineering with Apache Projects, глава 9: Рекомендации на Spark MLlib"
head:
  - tag: title
    content: "Рекомендации на Spark MLlib: ALS, признаки, Flask | Инжиниринг Данных"
description: "Конспект главы 9 Practical Data Engineering with Apache Projects на русском. Признаки для ALS, обучение в Spark MLlib, рекомендации в Postgres и API на Flask."
sidebar:
  order: 9
  label: "9. Рекомендации на Spark MLlib"
tags:
  - books
  - spark
  - machine-learning
---

**Главная мысль:** персональные рекомендации для магазина OneShop строятся двумя Spark-конвейерами. Первый превращает просмотры и покупки в числовые признаки в слое `gold`. Второй обучает модель `ALS` и кладёт готовые рекомендации в Postgres, откуда их отдаёт Flask API.

## О чём глава

В [главах 2](/book-summaries/engineering/practical-data-engineering-with-apache-projects/02-data-lakehouse/) и [3](/book-summaries/engineering/practical-data-engineering-with-apache-projects/03-batch-etl-spark/) команда OneShop собрала `lakehouse`. Но всем покупателям показывают одни и те же товары, поэтому вовлечённость и конверсия низкие. Алекс, дата-сайентист, предлагает использовать историю из `lakehouse`. В отличие от [главы 8](/book-summaries/engineering/practical-data-engineering-with-apache-projects/08-flink-streaming-etl/), здесь нет потоков: всё считается пакетами.

Глава идёт в три шага: конвейер признаков, конвейер обучения `ALS` и Flask API для frontend-а.

![Путь данных от таблиц silver через признаки и модель ALS до Flask API и frontend](/assets/practical-data-engineering-with-apache-projects/ch09-pipeline.png)

## Подготовка lakehouse

Стек тот же, что в главе 3, плюс новый контейнер Flask. Скрипт `lakehouse-preparer.sh` наполняет слои `bronze` и `silver`. Обучающие данные лежат в `silver.purchases_enriched` и `silver.pageviews_by_items`. Пустую таблицу `gold.als_training_input` (`user_id`, `item_id`, `interaction_score`, `interaction_type`, `feature_ts`, `feature_version`) скрипт тоже создаёт, а заполнит её конвейер признаков.

В нашей лаборатории Iceberg лежит в каталоге Hadoop, а вместо `silver` Spark читает таблицы просмотров и покупок из Postgres: 60 пользователей, 30 товаров.

## Конвейер признаков

`Feature engineering` — это подготовка колонок для модели. Здесь она нужна, потому что `ALS` ждёт числовые id пользователя и товара и оценку, а в сырых данных такой оценки нет. Скрипт `compute_features.py` берёт неявную обратную связь (`implicit feedback`): просмотры и покупки.

Константа `FEATURE_VERSION` задаёт версию признаков: так проще воспроизвести модель и отследить изменения.

```python
# не запускается: фрагмент ch09_als.py, нужны Spark и Postgres; полный скрипт запускается ниже
view_counts = pageviews.groupBy("user_id", "item_id").agg(count("*").alias("view_count"))
purchase_counts = purchases.groupBy("user_id", "item_id").agg(count("*").alias("purchase_count"))
interactions = view_counts.join(purchase_counts, on=["user_id", "item_id"], how="outer") \
    .withColumn("view_count", coalesce(col("view_count"), lit(0))) \
    .withColumn("purchase_count", coalesce(col("purchase_count"), lit(0))) \
    .withColumn("interaction_score", col("view_count") * 1.0 + col("purchase_count") * 3.0)
```

Четыре шага:

1. Считаем просмотры для каждой пары `user_id` и `item_id`.
2. Так же считаем покупки.
3. Соединяем обе таблицы через `outer join`, чтобы не потерять пары, где был только просмотр или только покупка. Пропуски `coalesce()` заменяет нулями.
4. Считаем `interaction_score`: просмотр весит 1, покупка 3, потому что покупка важнее. Веса можно подбирать.

![Шаги конвейера признаков: подсчёт просмотров и покупок, outer join, interaction_score, StringIndexer и запись в gold](/assets/practical-data-engineering-with-apache-projects/ch09-features.png)

Затем `StringIndexer` превращает строковые `user_id` и `item_id` в целые индексы `user_idx` и `item_idx`: `ALS` работает только с целыми id. В итоговую таблицу индексы записываются под старыми именами колонок. К таблице добавляются `interaction_type` (`composite`), время `feature_ts` и `feature_version`. Результат записывается в `gold.als_training_input` в режиме `overwrite`.

> **Пояснение:** в gold лежат индексы, а не настоящие id. В коде книги нет обратного отображения, поэтому API вернёт индексы. Наш скрипт сохраняет словари `StringIndexer` в Postgres: `user_index` и `item_index`.

## Конвейер обучения ALS

`ALS` (`Alternating Least Squares`) — метод `collaborative filtering`.

> **Пояснение:** `ALS` раскладывает таблицу «пользователь — товар — оценка» на скрытые факторы (`latent factors`) пользователей и товаров. По ним он предсказывает, что понравится пользователю, даже если тот товар не видел.

Скрипт `train_and_serve_als.py` загружает признаки из `gold` и оставляет только ту версию признаков, которая равна `MODEL_VERSION`. Так модель не смешивает разные версии.

```python
# не запускается: фрагмент ch09_als.py, нужны Spark и Postgres; полный скрипт запускается ниже
als = ALS(maxIter=10, regParam=0.1, userCol="user_id", itemCol="item_id",
          ratingCol="interaction_score", implicitPrefs=True, coldStartStrategy="drop")
model = als.fit(als_input)
user_recs = model.recommendForAllUsers(5)
```

| Параметр | Что делает |
|---|---|
| `maxIter=10`, `regParam=0.1` | Число итераций и сила регуляризации |
| `implicitPrefs=True` | `interaction_score` считается силой сигнала, а не оценкой |
| `coldStartStrategy="drop"` | Пользователи без истории (`cold start`) не получают предсказаний |

Метод `recommendForAllUsers(5)` возвращает топ-5 товаров каждому пользователю. Скрипт разворачивает список через `explode`, добавляет `generated_at` и `model_version` и пишет всё в `user_recommendations` в Postgres: оттуда приложение быстро читает данные. Таблицу с ключом `(user_id, item_id)` создают заранее, а JDBC-драйвер Postgres передают в `spark-submit` через `--jars`.

> **Пояснение:** `overwrite` по умолчанию пересоздаёт таблицу, и первичный ключ пропадает. Опция `truncate=true` его сохраняет. Мы проверили оба варианта.

Весь путь запускает `ch09_als.py`:

```text
пар пользователь-товар: 574
строк в gold.als_training_input: 574
первичных ключей после overwrite: 0
первичных ключей после overwrite + truncate: 1
пользователей с рекомендациями: 60 из 60
рекомендаций всего: 300, из своей категории: 297, уже виденных: 299
пользователь 1001: [5002, 5004, 5006, 5007, 5009]
```

297 из 300 рекомендаций — товары из категории, которую пользователь смотрит чаще всего. Но 299 из них — товары, которые он уже смотрел или покупал: `ALS` их не исключает.

## Отдача через Flask

Flask выбрали, потому что он простой и лёгкий: на нём удобно делать небольшие сервисы. Функция `get_recommendations` в `app.py` читает `user_recommendations` через `psycopg2`, сортирует по `score` и ограничивает выдачу (по умолчанию 10). Маршрут `/recommend/<int:user_id>` вызывает её и возвращает JSON.

```python
# не запускается: нужны Flask и контейнер Postgres; тот же запрос выполняет ch09_serve.py
@app.route("/recommend/<int:user_id>")
def recommend(user_id):
    recommendations = get_recommendations(user_id)
    return jsonify({"user_id": user_id, "recommendations": recommendations})
```

В книге `curl` для пользователя 50 возвращает пять товаров с убывающим `score`, первым идёт товар 78 (около 0,0002). Наш `ch09_serve.py` повторяет запрос и переводит индексы в настоящие id:

```text
{"user_id": 1001, "recommendations": [{"item_id": 5007, "score": 1.1019}, {"item_id": 5009, "score": 1.1002}, {"item_id": 5004, "score": 1.033}, {"item_id": 5002, "score": 0.9943}, {"item_id": 5006, "score": 0.9582}]}
{"user_id": 9999, "recommendations": []}
```

## Зачем два конвейера

Авторы разделили признаки и обучение намеренно:

- их проще сопровождать, потому что каждый меняется отдельно;
- версионированные признаки может взять другая модель;
- их запускают с разной частотой: например, признаки каждый день, а модель раз в неделю.

![Два отдельных конвейера: признаки раз в день и обучение раз в неделю, между ними таблица gold с версией признаков](/assets/practical-data-engineering-with-apache-projects/ch09-two-pipelines.png)

Дальше систему можно развивать: запускать конвейеры по расписанию в `Airflow` ([глава 5](/book-summaries/engineering/practical-data-engineering-with-apache-projects/05-airflow/)), сравнивать модели в A/B-тесте, обновлять признаки через Kafka и Spark Streaming и следить за дрейфом модели.

## Итоги главы

- `ALS` из Spark MLlib — метод `collaborative filtering`: он учится на таблице «пользователь, товар, оценка».
- Оценку даёт конвейер признаков: просмотры весят 1, покупки 3.
- `StringIndexer` превращает id в целые индексы, которых требует `ALS`.
- Таблица `gold.als_training_input` хранит `feature_version`, и обучение берёт только нужную версию.
- Рекомендации лежат в Postgres, поэтому Flask API читает их быстро.
- Конвейеры признаков и обучения разделены, чтобы менять и запускать их независимо.

## Ключевые термины

| Термин | Значение |
|---|---|
| `ALS` | Метод рекомендаций в Spark MLlib |
| `collaborative filtering` | Рекомендации по поведению пользователей |
| `interaction_score` | Просмотры × 1 + покупки × 3 |
| `cold start` | Пользователь или товар без истории |

## Что это значит на практике

- Храните исходные id рядом с индексами `StringIndexer`, иначе API вернёт числа, которые нельзя сопоставить с товарами.
- Фильтруйте виденные и купленные товары до показа: `recommendForAllUsers` их не убирает.

## Практика в DuckDB

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку. Путь на Spark: `scripts/practical-de-apache-code/ch09_als.py`.

### Шаг 1. Считаем interaction_score

```sql
DROP TABLE IF EXISTS views;
DROP TABLE IF EXISTS buys;
CREATE TABLE views AS SELECT * FROM (VALUES
  ('u1','a'), ('u1','a'), ('u1','b'), ('u2','b'), ('u2','c'), ('u3','d')) t(user_id, item_id);
CREATE TABLE buys AS SELECT * FROM (VALUES
  ('u1','a'), ('u2','c'), ('u2','c'), ('u3','e')) t(user_id, item_id);

CREATE OR REPLACE TABLE interactions AS
WITH v AS (SELECT user_id, item_id, count(*) AS view_count FROM views GROUP BY ALL),
     p AS (SELECT user_id, item_id, count(*) AS purchase_count FROM buys GROUP BY ALL)
SELECT coalesce(v.user_id, p.user_id) AS user_id,
       coalesce(v.item_id, p.item_id) AS item_id,
       coalesce(view_count, 0) AS view_count,
       coalesce(purchase_count, 0) AS purchase_count,
       coalesce(view_count, 0) * 1.0 + coalesce(purchase_count, 0) * 3.0 AS interaction_score
FROM v FULL OUTER JOIN p ON v.user_id = p.user_id AND v.item_id = p.item_id;

SELECT * FROM interactions ORDER BY user_id, item_id;
```

```text
┌─────────┬─────────┬────────────┬────────────────┬───────────────────┐
│ user_id │ item_id │ view_count │ purchase_count │ interaction_score │
│ varchar │ varchar │   int64    │     int64      │   decimal(22,1)   │
├─────────┼─────────┼────────────┼────────────────┼───────────────────┤
│ u1      │ a       │          2 │              1 │               5.0 │
│ u1      │ b       │          1 │              0 │               1.0 │
│ u2      │ b       │          1 │              0 │               1.0 │
│ u2      │ c       │          1 │              2 │               7.0 │
│ u3      │ d       │          1 │              0 │               1.0 │
│ u3      │ e       │          0 │              1 │               3.0 │
└─────────┴─────────┴────────────┴────────────────┴───────────────────┘
```

Пара `u3, e` куплена, но не просмотрена: без `outer join` она бы потерялась.

### Шаг 2. Проверяем

```sql
SELECT count(*) AS null_rows
FROM interactions
WHERE view_count IS NULL OR purchase_count IS NULL;
```

```text
┌───────────┐
│ null_rows │
│   int64   │
├───────────┤
│         0 │
└───────────┘
```

### Шаг 3. Индексы как у StringIndexer

`StringIndexer` даёт индекс 0 самой частой метке, равные идут по алфавиту.

```sql
CREATE OR REPLACE TABLE user_index AS
SELECT user_id, row_number() OVER (ORDER BY count(*) DESC, user_id) - 1 AS user_idx
FROM interactions GROUP BY user_id;

SELECT * FROM user_index ORDER BY user_idx;
```

```text
┌─────────┬──────────┐
│ user_id │ user_idx │
│ varchar │  int64   │
├─────────┼──────────┤
│ u1      │        0 │
│ u2      │        1 │
│ u3      │        2 │
└─────────┴──────────┘
```

### Задания

1. Найдите три товара с самой большой суммой `interaction_score`.
2. Найдите товары, с которыми `u1` ещё не взаимодействовал.

<details><summary>Решение</summary>

```sql
SELECT item_id, sum(interaction_score) AS total_score
FROM interactions
GROUP BY item_id
ORDER BY total_score DESC, item_id
LIMIT 3;
```

```text
┌─────────┬───────────────┐
│ item_id │  total_score  │
│ varchar │ decimal(38,1) │
├─────────┼───────────────┤
│ c       │           7.0 │
│ a       │           5.0 │
│ e       │           3.0 │
└─────────┴───────────────┘
```

```sql
SELECT i.item_id
FROM (SELECT DISTINCT item_id FROM interactions) i
WHERE NOT EXISTS (SELECT 1 FROM interactions x WHERE x.user_id = 'u1' AND x.item_id = i.item_id)
ORDER BY i.item_id;
```

```text
┌─────────┐
│ item_id │
│ varchar │
├─────────┤
│ c       │
│ d       │
│ e       │
└─────────┘
```

</details>

## Вопросы для самопроверки

1. Почему `ALS` нельзя обучить на сырых таблицах просмотров и покупок?
2. Зачем покупке дают вес 3, а просмотру 1?
3. Зачем фильтровать признаки по `feature_version` при обучении?
4. Что случится с первичным ключом при записи через JDBC в режиме `overwrite`?
5. Какие плюсы у раздельных конвейеров признаков и обучения?

Предыдущая: [Потоковый ETL и аномалии на Flink](/book-summaries/engineering/practical-data-engineering-with-apache-projects/08-flink-streaming-etl/). Следующая: [Векторный поиск в pgvector](/book-summaries/engineering/practical-data-engineering-with-apache-projects/10-pgvector-search/).
