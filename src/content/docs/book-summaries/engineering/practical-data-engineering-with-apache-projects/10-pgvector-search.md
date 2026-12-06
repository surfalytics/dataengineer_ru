---
title: "Practical Data Engineering with Apache Projects, глава 10: Векторный поиск в pgvector"
head:
  - tag: title
    content: "Поиск по смыслу в Postgres: embeddings и pgvector | Инжиниринг Данных"
description: "Конспект главы 10 Practical Data Engineering with Apache Projects на русском. Embeddings, поиск по близости, расширение pgvector, оператор <=>, поиск по отзывам."
sidebar:
  order: 10
  label: "10. Векторный поиск в pgvector"
tags:
  - books
  - pgvector
  - embeddings
---

**Главная мысль:** для поиска по смыслу не нужна отдельная векторная база. Хватит Postgres с `pgvector`: текст превращают в `embedding`, кладут в колонку `vector(384)` и ищут оператором `<=>`.

## О чём глава

После [рекомендаций на Spark MLlib](/book-summaries/engineering/practical-data-engineering-with-apache-projects/09-spark-mllib-recommendations/) команда OneShop берёт задачу из мира AI. Поддержка клиентов хочет искать в отзывах похвалу, жалобы и точки роста, причём по смыслу, а не по словам. Глава объясняет `embedding`, поиск по близости, `pgvector` и поиск в Streamlit.

![Как отзывы и запрос превращаются в векторы, а Postgres находит ближайшие отзывы](/assets/practical-data-engineering-with-apache-projects/ch10-search-pipeline.png)

Верхний ряд схемы выполняется один раз для каждого отзыва, нижний — при каждом поиске, с той же моделью.

## Embeddings и поиск по близости

### Что такое embedding

`Embedding` — это вектор чисел, который описывает смысл данных (текста, картинки, звука) в многомерном пространстве. Автор сравнивает его с координатами на карте: Париж лежит ближе к Риму, чем к Токио. Так же и тексты с похожим смыслом оказываются рядом. Например, фразы «I love this product» и «This item is fantastic» близки, хотя общих слов у них почти нет.

![Отзывы про сервис лежат рядом с запросом про сервис, остальные далеко](/assets/practical-data-engineering-with-apache-projects/ch10-embedding-space.png)

На схеме запрос про сервис ближе всего к отзывам про сервис.

### Как работает поиск по близости

Когда тексты стали векторами, поиск превращается в математику: нужно найти векторы, самые близкие к вектору запроса. Автор называет три меры близости.

| Мера | Что измеряет | Оператор `pgvector` |
|---|---|---|
| `cosine similarity` | косинус угла, от −1 до 1; 1 — одно направление | `<=>` (отдаёт `cosine distance`) |
| `Euclidean distance` | длину прямой между двумя точками | `<->` |
| `dot product` | скалярное произведение векторов | `<#>` (отдаёт минус произведения) |

### Векторные базы и pgvector

Обычные базы плохо справляются с векторами: нужны особые индексы, а расстояния дорого считать на больших объёмах. Векторные базы (Pinecone, Weaviate, Milvus) решают это индексами вроде `HNSW` и `IVF`.

`pgvector` — открытая альтернатива: тип `vector`, операторы расстояния и индексы `IVFFlat` и `HNSW` внутри Postgres. Автор ценит, что отдельная система не нужна.

Операторы можно проверить на векторах из трёх чисел, где оси условные: сервис, доставка, товар. Запрос `[1,0,0]` означает «про сервис».

```sql
-- Postgres, база ch10
SET client_min_messages = warning;
CREATE EXTENSION IF NOT EXISTS vector;
DROP TABLE IF EXISTS toy;
CREATE TABLE toy (id int PRIMARY KEY, review text, v vector(3));
INSERT INTO toy VALUES
  (1, 'Оператор был вежлив и всё объяснил', '[0.9,0.1,0.0]'),
  (2, 'Поддержка быстро вернула деньги',    '[0.8,0.3,0.1]'),
  (3, 'Курьер опоздал на три дня',           '[0.1,0.9,0.1]'),
  (4, 'Посылка пришла вовремя',              '[0.0,0.8,0.2]'),
  (5, 'Куртка тёплая и сидит хорошо',        '[0.0,0.1,0.9]'),
  (6, 'Экран пришёл разбитым',               '[0.1,0.4,0.8]');
SELECT id, review,
       round((v <=> '[1,0,0]')::numeric, 3) AS cosine,
       round((v <-> '[1,0,0]')::numeric, 3) AS euclid,
       round(((v <#> '[1,0,0]') * -1)::numeric, 3) AS dot
FROM toy ORDER BY cosine, id;
```

```text
 id |               review               | cosine | euclid |  dot  
----+------------------------------------+--------+--------+-------
  1 | Оператор был вежлив и всё объяснил |  0.006 |  0.141 | 0.900
  2 | Поддержка быстро вернула деньги    |  0.070 |  0.374 | 0.800
  6 | Экран пришёл разбитым              |  0.889 |  1.269 | 0.100
  3 | Курьер опоздал на три дня          |  0.890 |  1.277 | 0.100
  4 | Посылка пришла вовремя             |  1.000 |  1.296 | 0.000
  5 | Куртка тёплая и сидит хорошо       |  1.000 |  1.349 | 0.000
(6 rows)
```

Отзывы про сервис ближе всех по всем трём мерам. Столбец `dot` в запросе умножен на −1, потому что `<#>` отдаёт минус произведения.

Индекс создаётся одной командой. Без индекса вектор запроса сравнивается со всеми строками. `HNSW` ищет приближённо, зато быстро.

```sql
-- Postgres, база ch10
SET client_min_messages = warning;
CREATE INDEX toy_hnsw ON toy USING hnsw (v vector_cosine_ops);
SELECT indexdef FROM pg_indexes WHERE indexname = 'toy_hnsw';
```

```text
                               indexdef                               
----------------------------------------------------------------------
 CREATE INDEX toy_hnsw ON public.toy USING hnsw (v vector_cosine_ops)
(1 row)
```

## Окружение и таблица

Книга запускает два контейнера: `postgres` на образе `pgvector/pgvector:pg16` и `streamlit`. Расширение в образе есть, но его надо включить: `CREATE EXTENSION IF NOT EXISTS vector;`.

Таблица `reviews` обычная, кроме колонки `review_embedding vector(384)`. Число 384 — размерность вектора, и она должна совпадать с моделью: `all-MiniLM-L6` даёт 384 числа, `MPNet-base` — 768. В нашем примере Postgres 17 с `pgvector` работает в Docker без Streamlit, а все шаги запускаются из Python.

## Генерация embeddings

Скрипт `embedding_generator.py` берёт готовую модель `all-MiniLM-L6-v2` из `sentence-transformers`. Она превращает предложение в 384 числа. Модель лёгкая и быстрая, но даёт хорошее качество. Дальше скрипт читает все отзывы из Postgres, считает `embedding` каждого и записывает его в `review_embedding` командой `UPDATE`.

## Поиск в Streamlit

Интерфейс минимален: поле для текста, ползунок «сколько отзывов показать» и кнопка Search. В `app.py` две ключевые функции:

- `load_model()` загружает модель один раз: декоратор `@st.cache_resource` кэширует её, потому что загрузка модели дорогая.
- `find_similar_reviews()` кодирует запрос той же моделью и выполняет `ORDER BY review_embedding <=> запрос LIMIT N`. SQL-запрос возвращает имя клиента, отзыв и расстояние.

Модель для запроса и для отзывов должна быть одна, иначе векторы нельзя сравнивать. Streamlit разбирали в [главе 7](/book-summaries/engineering/practical-data-engineering-with-apache-projects/07-clickhouse-dashboard/).

## Проверка поиска по смыслу

Автор вводит «The customer service was very helpful and kind.» и ждёт отзывы про «friendly staff» и «great support», в которых этих слов может не быть. А обычный `ILIKE` нашёл бы только точные слова.

![Поиск по ключевым словам не находит ничего, поиск по близости находит близкие по смыслу отзывы](/assets/practical-data-engineering-with-apache-projects/ch10-keyword-vs-vector.png)

Повторим скриптом: он создаёт базу `ch10_py`, грузит 12 отзывов, считает `embedding`, ищет и строит `HNSW`-индекс.

```python
"""Глава 10: поиск по смыслу в Postgres с pgvector. Отзывы, embedding, оператор <=>, сравнение с ILIKE."""
import psycopg
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

REVIEWS = [
    ("Anna", "The support agent was friendly and solved my problem in minutes."),
    ("Ben", "Great assistance from the staff, they answered every question patiently."),
    ("Carla", "Delivery took three weeks and nobody replied to my emails."),
    ("Dan", "The jacket is warm and fits perfectly. I love it."),
    ("Eva", "The package arrived with a broken screen and the box was damaged."),
    ("Femi", "Excellent quality for the price, I would buy it again."),
    ("Gus", "The checkout page crashed twice before my payment went through."),
    ("Hana", "Rude customer service. They refused to refund my order."),
    ("Ivan", "This blender is loud, but it crushes ice easily."),
    ("Jo", "Fast shipping and the item matched the photos exactly."),
    ("Liu", "Wonderful support team, they went out of their way to assist me."),
    ("Mia", "The return process was simple and the refund arrived in two days."),
]
PG = dict(host="localhost", port=5442, user="postgres", password="postgres", autocommit=True)

admin = psycopg.connect(dbname="postgres", **PG)
admin.execute("DROP DATABASE IF EXISTS ch10_py WITH (FORCE)")
admin.execute("CREATE DATABASE ch10_py")
con = psycopg.connect(dbname="ch10_py", **PG)
con.execute("CREATE EXTENSION vector")
register_vector(con)
con.execute("""CREATE TABLE reviews (review_id serial PRIMARY KEY, customer_name text,
               review text, review_embedding vector(384))""")
for name, text in REVIEWS:
    con.execute("INSERT INTO reviews (customer_name, review) VALUES (%s, %s)", (name, text))

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
rows = con.execute("SELECT review_id, review FROM reviews ORDER BY review_id").fetchall()
vectors = model.encode([text for _, text in rows])
for (review_id, _), vec in zip(rows, vectors):
    con.execute("UPDATE reviews SET review_embedding = %s WHERE review_id = %s", (vec, review_id))
print("размерность модели:", len(vectors[0]), "| отзывов:", len(rows))

def search(query, n=3):
    q = model.encode(query)
    sql = """SELECT customer_name, review, review_embedding <=> %s AS distance
             FROM reviews ORDER BY distance LIMIT %s"""
    for name, review, dist in con.execute(sql, (q, n)).fetchall():
        print(f"  {dist:.4f}  {name}: {review}")

for query in ["The customer service was very helpful and kind.", "my parcel got damaged"]:
    print("Запрос:", query)
    search(query)

hits = con.execute("SELECT count(*) FROM reviews WHERE review ILIKE '%helpful%'").fetchone()[0]
print("ILIKE '%helpful%' находит строк:", hits)

try:
    con.execute("INSERT INTO reviews (customer_name, review, review_embedding) VALUES ('x', 'x', '[1,2,3]')")
except psycopg.Error as e:
    print("Ошибка размерности:", str(e).splitlines()[0])

con.execute("CREATE INDEX reviews_hnsw ON reviews USING hnsw (review_embedding vector_cosine_ops)")
print(con.execute("SELECT indexdef FROM pg_indexes WHERE indexname = 'reviews_hnsw'").fetchone()[0])
```

```text
размерность модели: 384 | отзывов: 12
Запрос: The customer service was very helpful and kind.
  0.5239  Ben: Great assistance from the staff, they answered every question patiently.
  0.5392  Hana: Rude customer service. They refused to refund my order.
  0.5987  Liu: Wonderful support team, they went out of their way to assist me.
Запрос: my parcel got damaged
  0.4696  Eva: The package arrived with a broken screen and the box was damaged.
  0.6164  Gus: The checkout page crashed twice before my payment went through.
  0.6290  Hana: Rude customer service. They refused to refund my order.
ILIKE '%helpful%' находит строк: 0
Ошибка размерности: expected 384 dimensions, not 3
CREATE INDEX reviews_hnsw ON public.reviews USING hnsw (review_embedding vector_cosine_ops)
```

Первый запрос нашёл отзывы со словами «assistance» и «support team», а `ILIKE '%helpful%'` вернул 0 строк. Ещё одна проверка: вектор из трёх чисел в колонке `vector(384)` дал ошибку размерности.

> **Пояснение:** второй результат первого запроса — грубый отзыв Hana «Rude customer service». Модель ловит тему, а не тон, поэтому тональность нужно проверять отдельно.

## Embeddings в production

Автор предлагает четыре способа автоматизировать расчёт `embedding`.

![Четыре способа запускать расчёт embeddings для новых отзывов](/assets/practical-data-engineering-with-apache-projects/ch10-embedding-automation.png)

- Airflow по расписанию ([глава 5](/book-summaries/engineering/practical-data-engineering-with-apache-projects/05-airflow/)).
- Поток Kafka в реальном времени ([глава 6](/book-summaries/engineering/practical-data-engineering-with-apache-projects/06-cdc-kafka-debezium/)).
- Триггеры базы, которые ставят новые отзывы в очередь на расчёт.
- CI/CD для обновления модели с сохранением обратной совместимости.

## Итоги главы

- Поддержке OneShop нужен поиск отзывов по смыслу, и книга решает это в Postgres без отдельной векторной базы.
- `Embedding` — вектор чисел, в котором близкие по смыслу тексты лежат рядом.
- `pgvector` добавляет тип `vector`, операторы `<=>`, `<->`, `<#>` и индексы `HNSW` и `IVFFlat`.
- Размерность колонки `vector(384)` должна совпадать с моделью.
- Запрос кодируют той же моделью, что и отзывы, и сортируют строки по `<=>`.
- В production расчёт `embedding` автоматизируют через Airflow, Kafka, триггеры или CI/CD.

## Ключевые термины

| Термин | Значение |
|---|---|
| `embedding` | Вектор чисел, описывающий смысл текста |
| `cosine distance` | Расстояние по углу. Меньше значит ближе |
| `HNSW` / `IVFFlat` | Индексы `pgvector` для быстрого приближённого поиска |

## Что это значит на практике

- Начинайте с `pgvector`, если данные уже в Postgres.
- Фиксируйте модель и размерность в схеме. Смена модели означает пересчёт всех `embedding`.
- Считайте `embedding` вне запроса, пакетом или потоком. Индекс `HNSW` добавляйте, когда таблица вырастет.

## Практика в DuckDB

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку, а данные те же: шесть отзывов и трёхмерные векторы.

### Шаг 1. Создаём отзывы с векторами

```sql
CREATE OR REPLACE TABLE reviews AS
SELECT * FROM (VALUES
  (1, 'Оператор был вежлив и всё объяснил', [0.9, 0.1, 0.0]),
  (2, 'Поддержка быстро вернула деньги',    [0.8, 0.3, 0.1]),
  (3, 'Курьер опоздал на три дня',           [0.1, 0.9, 0.1]),
  (4, 'Посылка пришла вовремя',              [0.0, 0.8, 0.2]),
  (5, 'Куртка тёплая и сидит хорошо',        [0.0, 0.1, 0.9]),
  (6, 'Экран пришёл разбитым',               [0.1, 0.4, 0.8])
) AS t(id, review, v);
```

### Шаг 2. Проверяем

Размерность всех векторов должна быть 3.

```sql
SELECT count(*) AS отзывов, min(len(v)) AS мин_размерность, max(len(v)) AS макс_размерность FROM reviews;
```

```text
┌─────────┬─────────────────┬──────────────────┐
│ отзывов │ мин_размерность │ макс_размерность │
│  int64  │      int64      │      int64       │
├─────────┼─────────────────┼──────────────────┤
│       6 │               3 │                3 │
└─────────┴─────────────────┴──────────────────┘
```

### Задания

1. Найдите два отзыва, ближайших к запросу `[0.1, 0.9, 0.0]` («про доставку»). Используйте `list_cosine_similarity`.
2. Сравните поиск по слову `доставк` и поиск по близости (`similarity` больше 0,9). Сколько отзывов находит каждый способ?

<details><summary>Решение 1</summary>

```sql
SELECT id, review, round(list_cosine_similarity(v, [0.1, 0.9, 0.0]), 3) AS sim
FROM reviews ORDER BY sim DESC LIMIT 2;
```

```text
┌───────┬───────────────────────────┬────────┐
│  id   │          review           │  sim   │
│ int32 │          varchar          │ double │
├───────┼───────────────────────────┼────────┤
│     3 │ Курьер опоздал на три дня │  0.994 │
│     4 │ Посылка пришла вовремя    │  0.964 │
└───────┴───────────────────────────┴────────┘
```

Ближе всего отзывы про курьера и про вовремя пришедшую посылку.

</details>

<details><summary>Решение 2</summary>

```sql
SELECT 'по слову' AS способ, count(*) AS найдено FROM reviews WHERE review ILIKE '%доставк%'
UNION ALL
SELECT 'по смыслу', count(*) FROM reviews WHERE list_cosine_similarity(v, [0.1, 0.9, 0.0]) > 0.9;
```

```text
┌───────────┬─────────┐
│  способ   │ найдено │
│  varchar  │  int64  │
├───────────┼─────────┤
│ по слову  │       0 │
│ по смыслу │       2 │
└───────────┴─────────┘
```

Слова «доставка» нет ни в одном отзыве, но по смыслу найдено два.

</details>

Код главы: [`ch10_search.py`](https://github.com/surfalytics/dataengineer_ru/blob/main/scripts/practical-de-apache-code/ch10_search.py) и блоки `ch10_sql/` в той же папке.

## Вопросы для самопроверки

1. Почему размерность колонки `vector(384)` должна совпадать с моделью?
2. Почему запрос и отзывы кодируют одной моделью?
3. Чем поиск по близости отличается от `ILIKE`? Когда `ILIKE` ничего не найдёт?
4. Что даёт индекс `HNSW` и что вы теряете при его включении?

Предыдущая: [Рекомендации на Spark MLlib](/book-summaries/engineering/practical-data-engineering-with-apache-projects/09-spark-mllib-recommendations/). Это последняя глава книги.
