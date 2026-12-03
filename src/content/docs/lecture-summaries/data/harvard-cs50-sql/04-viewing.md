---
title: "CS50 SQL, лекция 4: Представления и CTE"
head:
  - tag: title
    content: "Представления и CTE в SQL: как сохранить запрос | Инжиниринг Данных"
description: "Конспект лекции 4 курса CS50 SQL (Harvard) на русском: представления, временные представления, CTE, разбиение данных, защита столбцов и мягкое удаление."
sidebar:
  order: 4
  label: "4. Представления и CTE"
tags:
  - lectures
  - sql
  - databases
---

**Главная мысль:** Представление (`view`) — это сохранённый запрос (`query`), который выглядит как таблица (`table`). Данных в нём нет: при каждом обращении база заново выполняет запрос к настоящим таблицам. Представления прячут сложные соединения, хранят «живые» агрегаты, делят таблицу на части и скрывают лишние столбцы. Если запрос нужен ненадолго, есть временное представление (`temporary view`) и `CTE` (общее табличное выражение).

🎬 [Видео лекции](https://www.youtube.com/watch?v=jZwGVuA8PMI) (1 ч 22 мин) · [Слайды](https://cs50.harvard.edu/sql/notes/4/) · Лектор: Carter Zenke

## О чём лекция

К этому моменту у нас уже много таблиц и связей (`relationship`) между ними ([лекция 1](/lecture-summaries/data/harvard-cs50-sql/01-relating/)), и мы умеем менять данные ([лекция 3](/lecture-summaries/data/harvard-cs50-sql/03-writing/)). Из-за этого читать данные стало труднее: один простой вопрос требует трёх таблиц. Лекция отвечает на вопрос: как сохранить запрос под именем и пользоваться им как таблицей.

Темы лекции:

- что такое представление и как его создать;
- четыре применения: упростить, агрегировать, разбить на части, защитить;
- временное представление и `CTE`: запрос, который живёт недолго;
- почему представление нельзя менять напрямую;
- мягкое удаление через представление и триггеры (`trigger`) `INSTEAD OF`.

![Три таблицы, запрос с JOIN и представление longlist. Под представлением четыре применения: упростить, агрегировать, разбить, защитить](/assets/harvard-cs50-sql/lec04-view-idea.png)

На рисунке слева три таблицы. Запрос в середине превращает их в одну виртуальную таблицу справа. Снизу — четыре причины, зачем она нужна. Остальная лекция разбирает их по очереди.

Все примеры работают в DuckDB. Лектор показывал их в SQLite. Где различия важны, мы их отмечаем. Данные учебные: список книг и оценок в духе International Booker Prize из первых лекций, но имена, годы и оценки условные.

## Представление: виртуальная таблица

▶ [00:17](https://youtu.be/jZwGVuA8PMI?t=17)

В лекции 1 мы разделили книги и авторов на три таблицы: `authors`, `books` и связующую таблицу (`junction table`) `authored`. Так выглядит связь «многие ко многим» (`many-to-many`): у книги может быть несколько авторов, у автора — несколько книг. Это правильное хранение, но неудобное чтение. Чтобы узнать, какую книгу написала Han Kang, нужно найти её `id` в `authors`, по нему найти `book_id` в `authored`, а по нему — название в `books`. Три таблицы и два перехода по ключам ради одной строки (`row`).

Лектор предлагает посмотреть на данные иначе. Если «соединить» таблицы по ключам (первичный ключ (`primary key`) одной совпадает с внешним ключом (`foreign key`) другой), служебные `id` больше не нужны. Остаются два столбца (`column`): `name` и `title`. Это и есть представление.

**Представление** (`view`) — это виртуальная таблица (`virtual table`), которую определяет запрос. Слово «виртуальная» важно: в представлении нет своих строк. База хранит только текст запроса. Результат запроса — снова таблица со строками и столбцами, поэтому к нему можно писать новые запросы.

Как это работает:

1. Мы пишем запрос, который из исходных таблиц (точка A) получает нужную таблицу (точка B).
2. Сохраняем запрос под именем.
3. Дальше обращаемся к имени так же, как к таблице. База подставляет сохранённый запрос и выполняет его.

Лектор называет четыре причины для представлений. Есть и другие, но в лекции разбирают эти четыре:

| Применение | Что делает |
|---|---|
| Упрощение | Прячет соединения нескольких таблиц за одним именем |
| Агрегирование | Хранит сводку (среднее, минимум, максимум) вместо сырых строк |
| Разбиение данных (`partitioning`) | Делит большую таблицу на логические части |
| Защита | Показывает не все столбцы |

Сначала создадим учебные таблицы. Блоки идут по порядку в одной сессии `duckdb`.

```sql
CREATE TABLE authors (id INTEGER PRIMARY KEY, name VARCHAR);
INSERT INTO authors VALUES
    (23, 'Eva Baltasar'), (24, 'Fernanda Melchor'), (27, 'Gauz'),
    (31, 'Han Kang'), (58, 'Olga Tokarczuk');

CREATE TABLE books (id INTEGER PRIMARY KEY, title VARCHAR, year INTEGER);
INSERT INTO books VALUES
    (1, 'Boulder', 2023), (4, 'Standing Heavy', 2023),
    (14, 'Paradais', 2022), (15, 'Hurricane Season', 2022),
    (74, 'The White Book', 2021), (78, 'Flights', 2021);

CREATE TABLE authored (
    author_id INTEGER REFERENCES authors (id),
    book_id   INTEGER REFERENCES books (id)
);
INSERT INTO authored VALUES (23, 1), (27, 4), (24, 14), (24, 15), (31, 74), (58, 78);

CREATE TABLE ratings (book_id INTEGER REFERENCES books (id), rating INTEGER);
INSERT INTO ratings VALUES
    (1, 4), (1, 3), (1, 4), (4, 5), (4, 4), (14, 3), (14, 3), (14, 4),
    (15, 4), (15, 5), (15, 5), (15, 4), (74, 2), (74, 3), (78, 4), (78, 4), (78, 3);
```

## Упрощение: один запрос вместо трёх

▶ [06:18](https://youtu.be/jZwGVuA8PMI?t=378)

Начнём с вопроса: какие книги написала Fernanda Melchor? Без представления у нас два пути. Первый — вложенные подзапросы (`subquery`). Идём изнутри наружу: сначала `id` автора, потом `book_id` по этому `id`, потом названия по `book_id`.

```sql
SELECT title
FROM books
WHERE id IN (
    SELECT book_id
    FROM authored
    WHERE author_id = (
        SELECT id FROM authors WHERE name = 'Fernanda Melchor'
    )
)
ORDER BY title;
```

```text
┌──────────────────┐
│      title       │
│     varchar      │
├──────────────────┤
│ Hurricane Season │
│ Paradais         │
└──────────────────┘
```

Второй путь — соединение таблиц (`JOIN`). Берём `authors`, присоединяем `authored` по условию `authors.id = authored.author_id`, затем `books` по условию `books.id = authored.book_id`. Условие после `ON` говорит, какие строки двух таблиц ложатся в одну.

```sql
SELECT name, title
FROM authors
JOIN authored ON authors.id = authored.author_id
JOIN books ON books.id = authored.book_id
ORDER BY name, title;
```

```text
┌──────────────────┬──────────────────┐
│       name       │      title       │
│     varchar      │     varchar      │
├──────────────────┼──────────────────┤
│ Eva Baltasar     │ Boulder          │
│ Fernanda Melchor │ Hurricane Season │
│ Fernanda Melchor │ Paradais         │
│ Gauz             │ Standing Heavy   │
│ Han Kang         │ The White Book   │
│ Olga Tokarczuk   │ Flights          │
└──────────────────┴──────────────────┘
```

Это уже именно то, что мы хотели: имя автора рядом с названием. Чтобы не писать запрос каждый раз, сохраняем его как представление. Синтаксис: `CREATE VIEW имя AS <запрос>`. Лектор называет представление `longlist`, как таблицу из лекции 0.

```sql
CREATE VIEW longlist AS
SELECT name, title
FROM authors
JOIN authored ON authors.id = authored.author_id
JOIN books ON books.id = authored.book_id;

SELECT view_name FROM duckdb_views() WHERE NOT internal;
```

```text
┌───────────┐
│ view_name │
│  varchar  │
├───────────┤
│ longlist  │
└───────────┘
```

После `CREATE VIEW` ничего не выводится: запрос не выполнялся, он только сохранён в схеме (`schema`). В SQLite его покажет команда `.schema`, в DuckDB — системная функция `duckdb_views()`, как выше. Теперь вопрос про Fernanda Melchor сводится к одной строке:

```sql
SELECT title FROM longlist WHERE name = 'Fernanda Melchor' ORDER BY title;
```

```text
┌──────────────────┐
│      title       │
│     varchar      │
├──────────────────┤
│ Hurricane Season │
│ Paradais         │
└──────────────────┘
```

Вместо трёх вложенных запросов получился один `WHERE`. При этом место на диске почти не тратится: данные по-прежнему лежат в трёх исходных таблицах, а в схеме добавилась лишь строка с текстом запроса.

> **Пояснение:** в dbt представление — это модель с `materialized='view'`. Принцип тот же: имя, за которым стоит `SELECT`. Аналитики пишут запросы к понятному имени, а не к цепочке соединений.

**Вопрос из зала:** можно ли сортировать результат представления? Ответ лектора: да, представление ведёт себя как таблица, поэтому к нему можно добавить `ORDER BY`.

```sql
SELECT name, title FROM longlist ORDER BY title;
```

```text
┌──────────────────┬──────────────────┐
│       name       │      title       │
│     varchar      │     varchar      │
├──────────────────┼──────────────────┤
│ Eva Baltasar     │ Boulder          │
│ Olga Tokarczuk   │ Flights          │
│ Fernanda Melchor │ Hurricane Season │
│ Fernanda Melchor │ Paradais         │
│ Gauz             │ Standing Heavy   │
│ Han Kang         │ The White Book   │
└──────────────────┴──────────────────┘
```

`ORDER BY` можно добавить и в сам запрос представления. Тогда представление будет отдавать строки по алфавиту без отдельной сортировки. Но надёжнее всего сортировать в запросе к представлению: порядок строк гарантирует только внешний `ORDER BY`.

Частая ошибка — думать, что представление хранит копию данных. Это не так: любое изменение исходных таблиц сразу видно в представлении, потому что запрос выполняется заново при каждом обращении.

## Агрегирование: среднее без хранения среднего

▶ [21:15](https://youtu.be/jZwGVuA8PMI?t=1275)

У нас есть таблица `ratings`: каждая строка — оценка одного читателя для одной книги. Отдельные оценки нам обычно не нужны, нужна средняя по книге. Лектор спрашивает: зачем тогда хранить сырые оценки? Ответ: из них можно посчитать любую статистику — среднее, минимум, максимум, медиану, число голосов. Если хранить только среднее, остальное уже не вернуть.

Среднее считает агрегатная функция (`aggregate function`) `AVG`. Она сжимает группу строк в одно число. Группы задаёт `GROUP BY`: все оценки одной книги сливаются в одну строку. На слайде лектора у книги 1 три оценки (4, 3, 4), и среднее равно 3,67. У книги 2 оценки 2 и 3, среднее 2,5.

```sql
SELECT book_id, AVG(rating) AS rating
FROM ratings
GROUP BY book_id
ORDER BY book_id;
```

```text
┌─────────┬────────────────────┐
│ book_id │       rating       │
│  int32  │       double       │
├─────────┼────────────────────┤
│       1 │ 3.6666666666666665 │
│       4 │                4.5 │
│      14 │ 3.3333333333333335 │
│      15 │                4.5 │
│      74 │                2.5 │
│      78 │ 3.6666666666666665 │
└─────────┴────────────────────┘
```

Результат некрасивый: длинные дробные хвосты, и нет названий. Два улучшения подсказали слушатели. Первое — `ROUND(..., 2)` оставляет два знака после запятой. Второе — присоединить `books`, чтобы увидеть название и год. Ключ для соединения: `ratings.book_id` равен `books.id`.

```sql
SELECT book_id, title, year, ROUND(AVG(rating), 2) AS rating
FROM ratings
JOIN books ON ratings.book_id = books.id
GROUP BY book_id, title, year
ORDER BY book_id;
```

```text
┌─────────┬──────────────────┬───────┬────────┐
│ book_id │      title       │ year  │ rating │
│  int32  │     varchar      │ int32 │ double │
├─────────┼──────────────────┼───────┼────────┤
│       1 │ Boulder          │  2023 │   3.67 │
│       4 │ Standing Heavy   │  2023 │    4.5 │
│      14 │ Paradais         │  2022 │   3.33 │
│      15 │ Hurricane Season │  2022 │    4.5 │
│      74 │ The White Book   │  2021 │    2.5 │
│      78 │ Flights          │  2021 │   3.67 │
└─────────┴──────────────────┴───────┴────────┘
```

Обратите внимание на `GROUP BY book_id, title, year`. SQLite позволяет написать `GROUP BY book_id`, как в лекции. DuckDB и PostgreSQL строже: каждый столбец в `SELECT`, который не агрегат, надо перечислить в `GROUP BY`. Тут `title` и `year` однозначно следуют из `book_id`, но база этого не знает.

Теперь сохраним запрос как представление `average_book_ratings`. Аналитики смогут пользоваться им, не зная про соединения.

```sql
CREATE VIEW average_book_ratings AS
SELECT book_id, title, year, ROUND(AVG(rating), 2) AS rating
FROM ratings
JOIN books ON ratings.book_id = books.id
GROUP BY book_id, title, year;

SELECT * FROM average_book_ratings ORDER BY book_id;
```

```text
┌─────────┬──────────────────┬───────┬────────┐
│ book_id │      title       │ year  │ rating │
│  int32  │     varchar      │ int32 │ double │
├─────────┼──────────────────┼───────┼────────┤
│       1 │ Boulder          │  2023 │   3.67 │
│       4 │ Standing Heavy   │  2023 │    4.5 │
│      14 │ Paradais         │  2022 │   3.33 │
│      15 │ Hurricane Season │  2022 │    4.5 │
│      74 │ The White Book   │  2021 │    2.5 │
│      78 │ Flights          │  2021 │   3.67 │
└─────────┴──────────────────┴───────┴────────┘
```

Главное преимущество: представление всегда «свежее». Добавим две новые оценки для книги 1 и спросим то же самое ещё раз.

```sql
INSERT INTO ratings VALUES (1, 5), (1, 5);

SELECT * FROM average_book_ratings WHERE book_id = 1;
```

```text
┌─────────┬─────────┬───────┬────────┐
│ book_id │  title  │ year  │ rating │
│  int32  │ varchar │ int32 │ double │
├─────────┼─────────┼───────┼────────┤
│       1 │ Boulder │  2023 │    4.2 │
└─────────┴─────────┴───────┴────────┘
```

Среднее выросло с 3,67 до 4,2. Мы ничего не пересчитывали и не обновляли: запрос просто выполнился заново на новых данных. Если бы мы хранили среднее в отдельной таблице, её пришлось бы обновлять вручную или заданием по расписанию.

> **Пояснение:** у такой свежести есть цена. Каждое обращение к представлению заново читает и группирует все оценки. На миллионах строк это заметно. Для таких случаев в хранилищах данных используют материализованные представления, которые хранят результат. В этой лекции их нет.

## Временные представления

▶ [32:58](https://youtu.be/jZwGVuA8PMI?t=1978)

Обычное представление живёт в схеме базы постоянно, и его видят все, кто подключился. Иногда аналитику нужно представление только для себя и только на сегодня. Для этого есть временное представление (`temporary view`): `CREATE TEMPORARY VIEW`. Оно живёт до конца соединения с базой. Закрыли соединение (в SQLite `.quit`) — представления нет.

Лектор строит временное представление поверх обычного. Это важное свойство: представление можно использовать в запросе к другому представлению. Мы хотим среднюю оценку по годам. Строим её из `average_book_ratings`, где год уже есть.

```sql
CREATE TEMPORARY VIEW average_ratings_by_year AS
SELECT year, ROUND(AVG(rating), 2) AS rating
FROM average_book_ratings
GROUP BY year;

SELECT * FROM average_ratings_by_year ORDER BY year;
```

```text
┌───────┬────────┐
│ year  │ rating │
│ int32 │ double │
├───────┼────────┤
│  2021 │   3.09 │
│  2022 │   3.92 │
│  2023 │   4.35 │
└───────┴────────┘
```

Слушатель верно заметил, что временные представления удобны для проверки идей: можно пробовать запрос, ничего не оставляя в схеме. Постоянное представление нужно, когда разработчик хочет, чтобы оно было в базе всегда и при любом подключении.

Здесь есть ловушка. Мы взяли среднее от средних: сначала среднее по каждой книге, потом среднее этих чисел по году. Это не то же самое, что среднее по всем оценкам года. Книга с тремя оценками весит столько же, сколько книга с одной. Сравним оба способа:

```sql
SELECT
    y.year,
    y.rating AS avg_of_book_avgs,
    ROUND(AVG(r.rating), 2) AS avg_of_all_ratings
FROM average_ratings_by_year AS y
JOIN books AS b ON b.year = y.year
JOIN ratings AS r ON r.book_id = b.id
GROUP BY y.year, y.rating
ORDER BY y.year;
```

```text
┌───────┬──────────────────┬────────────────────┐
│ year  │ avg_of_book_avgs │ avg_of_all_ratings │
│ int32 │      double      │       double       │
├───────┼──────────────────┼────────────────────┤
│  2021 │             3.09 │                3.2 │
│  2022 │             3.92 │                4.0 │
│  2023 │             4.35 │               4.29 │
└───────┴──────────────────┴────────────────────┘
```

Числа разные. Какой способ нужен, зависит от вопроса: «насколько хороша книга в среднем» или «как оценивают читатели в этом году». Лектор не обсуждал эту разницу, но в аналитике на ней часто ошибаются.

## CTE: представление на один запрос

▶ [38:49](https://youtu.be/jZwGVuA8PMI?t=2329)

**`CTE`** (общее табличное выражение, `common table expression`) — это представление, которое живёт ровно один запрос. У нас теперь три срока жизни:

| Что | Где живёт | Как создать |
|---|---|---|
| Представление | В схеме, пока его не удалят | `CREATE VIEW` |
| Временное представление | До закрытия соединения | `CREATE TEMPORARY VIEW` |
| `CTE` | Один запрос | `WITH имя AS (...)` |

![Три срока жизни: представление живёт в схеме, временное представление до конца соединения, CTE один запрос](/assets/harvard-cs50-sql/lec04-lifetimes.png)

Слева направо срок жизни сокращается. Чем короче срок, тем меньше следов остаётся в базе.

Синтаксис такой: в начале запроса пишем `WITH`, имя, `AS` и в скобках запрос. После скобки можно через запятую добавить ещё `CTE`, а потом идёт обычный `SELECT`, который может обращаться к этим именам. Лектор пересчитывает среднее по годам, но теперь без постоянного представления. Для этого он сначала удаляет `average_book_ratings` командой `DROP VIEW`, чтобы освободить имя, и пишет то же самое внутри `WITH`. Мы сделаем это без удаления и дадим `CTE` другое имя.

```sql
WITH book_avg AS (
    SELECT book_id, year, ROUND(AVG(rating), 2) AS rating
    FROM ratings
    JOIN books ON ratings.book_id = books.id
    GROUP BY book_id, year
)
SELECT year, ROUND(AVG(rating), 2) AS rating
FROM book_avg
GROUP BY year
ORDER BY year;
```

```text
┌───────┬────────┐
│ year  │ rating │
│ int32 │ double │
├───────┼────────┤
│  2021 │   3.09 │
│  2022 │   3.92 │
│  2023 │   4.35 │
└───────┴────────┘
```

Результат совпадает с временным представлением. Запрос стал читаться сверху вниз: сначала «что считаем по книгам», потом «что считаем по годам». Если подзапрос нужен дважды или хочется дать ему понятное имя, `CTE` лучше вложенного `SELECT`. В практике ниже `CTE` обращается к своему имени два раза.

Теперь проверим срок жизни на деле. Скрипт создаёт файл базы, обычное и временное представление, а потом закрывает соединение и открывает его заново.

```python
# Сколько живут представление, временное представление и CTE.
# Нужен файл базы: так можно закрыть соединение и открыть его заново.
import os
import tempfile

import duckdb

path = os.path.join(tempfile.mkdtemp(), "demo.duckdb")


def try_query(con, sql):
    """Возвращает результат или первую строку ошибки."""
    try:
        return con.sql(sql).fetchall()
    except duckdb.Error as e:
        return str(e).splitlines()[0]


con = duckdb.connect(path)
con.sql("CREATE TABLE ratings (book_id INTEGER, rating INTEGER)")
con.sql("INSERT INTO ratings VALUES (1, 4), (1, 3), (2, 2)")
avg_sql = "SELECT book_id, AVG(rating) AS rating FROM ratings GROUP BY book_id"
con.sql("CREATE VIEW avg_saved AS " + avg_sql)
con.sql("CREATE TEMPORARY VIEW avg_temp AS " + avg_sql)

print("CTE в своём запросе:", con.sql("WITH a AS (SELECT 1 AS x) SELECT x FROM a").fetchall())
print("CTE в следующем запросе:", try_query(con, "SELECT x FROM a"))
print("Соединение 1, обычное представление:", try_query(con, "SELECT COUNT(*) FROM avg_saved"))
print("Соединение 1, временное представление:", try_query(con, "SELECT COUNT(*) FROM avg_temp"))
con.close()

con = duckdb.connect(path)  # новое соединение с тем же файлом
print("Соединение 2, обычное представление:", try_query(con, "SELECT COUNT(*) FROM avg_saved"))
print("Соединение 2, временное представление:", try_query(con, "SELECT COUNT(*) FROM avg_temp"))
```

```text
CTE в своём запросе: [(1,)]
CTE в следующем запросе: Catalog Error: Table with name a does not exist!
Соединение 1, обычное представление: [(2,)]
Соединение 1, временное представление: [(2,)]
Соединение 2, обычное представление: [(2,)]
Соединение 2, временное представление: Catalog Error: Table with name avg_temp does not exist!
```

Результат: `CTE` пропала сразу после своего запроса. Обычное представление пережило новое соединение. Временное представление там уже не найдено. В SQLite после `.quit` будет похожая ошибка `no such table`.

Лектор подводит итог: представления, временные представления и `CTE` позволяют не хранить статистику в базе. Мы храним сырые данные, а средние и суммы считаем при обращении.

## Разбиение данных

▶ [44:28](https://youtu.be/jZwGVuA8PMI?t=2668)

Третье применение — разбить большую таблицу на логические части. Сайт International Booker Prize показывает отдельную страницу на каждый год. У нас все книги в одной таблице. Допустим, приложению удобнее иметь «таблицу» на каждый год.

Чтобы выбрать книги одного года, достаточно `WHERE year = 2022`. Каждый такой срез лектор называет **partition** — часть данных, выделенная по условию, здесь по году. Дальше срез сохраняется как представление:

```sql
CREATE VIEW books_2022 AS SELECT id, title FROM books WHERE year = 2022;
CREATE VIEW books_2021 AS SELECT id, title FROM books WHERE year = 2021;

SELECT * FROM books_2022 ORDER BY id;
```

```text
┌───────┬──────────────────┐
│  id   │      title       │
│ int32 │     varchar      │
├───────┼──────────────────┤
│    14 │ Paradais         │
│    15 │ Hurricane Season │
└───────┴──────────────────┘
```

Лектор назвал представления просто `"2022"` и `"2021"`: имя из цифр нужно брать в кавычки. Лектор обсуждает выбор имени. Длинное `books_nominated_in_2021` понятно, но тяжело читать. Короткое `2021` легко писать, но по нему не понять, что внутри. Это компромисс между краткостью и ясностью. Мы выбрали вариант посередине: `books_2022`.

> **Пояснение:** в хранилищах данных слово «разбиение» (partitioning) чаще означает физическое деление таблицы на файлы или папки по значению столбца. Здесь всё иначе: данные лежат целиком в одной таблице, а представление лишь показывает часть строк. Ускорения от этого нет.

**Вопрос из зала:** зачем два представления, если можно сделать одно и менять год в `WHERE`? Ответ лектора: это компромисс. Одно общее представление придётся каждый раз снова фильтровать. Разбиение полезно, когда книг не 78, как в базе лектора, а тысячи или миллионы: тогда удобно иметь отдельное представление на каждую логическую часть.

**Вопрос из зала:** если изменить таблицу, обновится ли представление? Ответ лектора: да, оно покажет новые данные, потому что запрос выполняется заново. А вот менять само представление нельзя. У него нет собственных данных, оно только собирает их из таблиц. Покажем на примере: у книги в 2021 году опечатка в названии.

```python
# Представление нельзя менять: UPDATE, DELETE и INSERT дают ошибку.
# Менять нужно таблицу под ним, и представление сразу покажет новые данные.
import duckdb

con = duckdb.connect()
con.sql("CREATE TABLE books (id INTEGER, title VARCHAR, year INTEGER)")
con.sql("INSERT INTO books VALUES (34, 'Minor Detial', 2021), (39, 'The Perfect Nine', 2021)")
con.sql("CREATE VIEW books_2021 AS SELECT id, title FROM books WHERE year = 2021")

for sql in [
    "UPDATE books_2021 SET title = 'Minor Detail' WHERE id = 34",
    "DELETE FROM books_2021 WHERE id = 34",
    "INSERT INTO books_2021 VALUES (40, 'New Book')",
]:
    try:
        con.sql(sql)
    except duckdb.Error as e:
        print(sql.split()[0], "->", str(e).splitlines()[0])

con.sql("UPDATE books SET title = 'Minor Detail' WHERE id = 34")  # правим таблицу
print("После правки таблицы:", con.sql("SELECT title FROM books_2021 ORDER BY id").fetchall())
```

```text
UPDATE -> Binder Error: Can only update base table!
DELETE -> Binder Error: Can only delete from base table!
INSERT -> Catalog Error: books_2021 is not an table
После правки таблицы: [('Minor Detail',), ('The Perfect Nine',)]
```

`UPDATE` и `DELETE` дают ошибку «можно менять только базовую таблицу». `INSERT` тоже не проходит. SQLite отвечает похоже: `cannot modify 2021 because it is a view`. Выход один: править таблицу под представлением, и представление тут же покажет исправление. Если под представлением несколько таблиц (как у `longlist`), обновить его тем более нельзя: непонятно, какую таблицу менять.

## Защита данных

▶ [53:10](https://youtu.be/jZwGVuA8PMI?t=3190)

Четвёртое применение — безопасность. Принцип такой: человеку нужно давать только ту информацию, которая ему нужна для работы (принцип минимальных привилегий, `least privilege`). Представление помогает ограничить набор столбцов.

Пример лектора: сервис поездок хранит таблицу `rides` с началом пути, концом и именем пассажира. Аналитик должен понять, какие маршруты популярны. Имя пассажира ему не нужно. Оно относится к `PII` (персональные данные, по которым можно узнать человека), и утечка недопустима.

```sql
CREATE TABLE rides (id INTEGER PRIMARY KEY, origin VARCHAR, destination VARCHAR, rider VARCHAR);
INSERT INTO rides VALUES
    (1, 'Good Egg Galaxy', 'Honeyhive Galaxy', 'Peach'),
    (2, 'Castle Courtyard', 'Cascade Kingdom', 'Mario'),
    (3, 'Metro Kingdom', 'Mushroom Kingdom', 'Luigi'),
    (4, 'Seaside Kingdom', 'Deep Woods', 'Bowser');

CREATE VIEW analysis AS
SELECT id, origin, destination, 'anonymous' AS rider
FROM rides;

SELECT * FROM analysis ORDER BY id;
```

```text
┌───────┬──────────────────┬──────────────────┬───────────┐
│  id   │      origin      │   destination    │   rider   │
│ int32 │     varchar      │     varchar      │  varchar  │
├───────┼──────────────────┼──────────────────┼───────────┤
│     1 │ Good Egg Galaxy  │ Honeyhive Galaxy │ anonymous │
│     2 │ Castle Courtyard │ Cascade Kingdom  │ anonymous │
│     3 │ Metro Kingdom    │ Mushroom Kingdom │ anonymous │
│     4 │ Seaside Kingdom  │ Deep Woods       │ anonymous │
└───────┴──────────────────┴──────────────────┴───────────┘
```

Запрос не выбирает настоящий `rider`, а подставляет в этот столбец константу `'anonymous'`. Так аналитик видит, что столбец существует, но значения скрыты. Представление можно отдать аналитику вместо таблицы.

Теперь подумаем как злоумышленник: что мешает аналитику прочитать саму таблицу `rides`? В SQLite ничего. Лектор объясняет: в SQLite нет управления доступом (`access control`). Файл базы отдают целиком или не отдают вовсе. Аналитик может напрямую обратиться к таблице поездок и легко узнать, кто ехал:

```sql
SELECT a.id, a.origin, r.rider
FROM analysis AS a
JOIN rides AS r ON r.id = a.id
ORDER BY a.id;
```

```text
┌───────┬──────────────────┬─────────┐
│  id   │      origin      │  rider  │
│ int32 │     varchar      │ varchar │
├───────┼──────────────────┼─────────┤
│     1 │ Good Egg Galaxy  │ Peach   │
│     2 │ Castle Courtyard │ Mario   │
│     3 │ Metro Kingdom    │ Luigi   │
│     4 │ Seaside Kingdom  │ Bowser  │
└───────┴──────────────────┴─────────┘
```

В системах управления базами данных (`DBMS`) с пользователями правила другие: администратор может выдать аналитику право читать только представление `analysis`, а таблицу `rides` оставить себе. Выглядит это так (синтаксис PostgreSQL):

```sql
-- не запускается: в DuckDB нет пользователей и команды GRANT
REVOKE ALL ON rides FROM analyst;
GRANT SELECT ON analysis TO analyst;
```

Выводы. Представление само по себе не защита: оно скрывает столбцы только от тех, кто видит лишь его. Защитой его делают права доступа. В DuckDB пользователей нет: это встроенная база в одном процессе. Поэтому аналитику передают не доступ, а копию данных: файл с результатом запроса к представлению.

## Мягкое удаление и триггеры INSTEAD OF

▶ [1:00:22](https://youtu.be/jZwGVuA8PMI?t=3622)

Последнее применение связывает представления с мягким удалением (`soft delete`) из [лекции 3](/lecture-summaries/data/harvard-cs50-sql/03-writing/). Вместо `DELETE` строку помечают в столбце `deleted`: 0 — строка живая, 1 — удалена. Лектор берёт таблицу `collections` Музея изящных искусств в Бостоне. Данные ниже придуманы.

Столбца `deleted` у таблицы пока нет. Добавляем его через `ALTER TABLE` со значением по умолчанию 0:

```sql
CREATE SEQUENCE collections_id START 1;
CREATE TABLE collections (
    id INTEGER PRIMARY KEY DEFAULT nextval('collections_id'),
    title VARCHAR,
    accession_number VARCHAR UNIQUE,
    acquired DATE
);
INSERT INTO collections (title, accession_number, acquired) VALUES
    ('Farmers Working at Dawn', '56.257', '1956-04-12'),
    ('Imaginative Landscape', '56.496', NULL),
    ('Profusion of Flowers', '56.257b', '1956-05-02'),
    ('Peonies and Butterflies', '56.100', '1956-01-30');

ALTER TABLE collections ADD COLUMN deleted INTEGER DEFAULT 0;

SELECT id, title, deleted FROM collections ORDER BY id;
```

```text
┌───────┬─────────────────────────┬─────────┐
│  id   │          title          │ deleted │
│ int32 │         varchar         │  int32  │
├───────┼─────────────────────────┼─────────┤
│     1 │ Farmers Working at Dawn │       0 │
│     2 │ Imaginative Landscape   │       0 │
│     3 │ Profusion of Flowers    │       0 │
│     4 │ Peonies and Butterflies │       0 │
└───────┴─────────────────────────┴─────────┘
```

Чтобы «удалить» картину, обновляем флаг. Чтобы видеть только живые записи, пишем `WHERE deleted = 0`. Этот запрос сохраняем как представление `current_collections`. В нём нет столбца `deleted`: он нужен таблице, а не читателям.

```sql
UPDATE collections SET deleted = 1 WHERE title = 'Farmers Working at Dawn';

CREATE VIEW current_collections AS
SELECT id, title, accession_number, acquired
FROM collections
WHERE deleted = 0;

SELECT id, title FROM current_collections ORDER BY id;
```

```text
┌───────┬─────────────────────────┐
│  id   │          title          │
│ int32 │         varchar         │
├───────┼─────────────────────────┤
│     2 │ Imaginative Landscape   │
│     3 │ Profusion of Flowers    │
│     4 │ Peonies and Butterflies │
└───────┴─────────────────────────┘
```

Таблица хранит все четыре записи, а представление показывает три. Приложение работает с представлением и «не знает» о флаге.

Проблема возникает, когда приложение захочет удалить запись через представление. `DELETE FROM current_collections` даст ту же ошибку, что мы видели выше: представление менять нельзя. Лектор находит выход в триггерах (`trigger`) — коде, который база запускает при `INSERT`, `UPDATE` или `DELETE`. В прошлой лекции триггеры срабатывали до (`BEFORE`) или после (`AFTER`) операции. Для представлений есть третий вариант: `INSTEAD OF`, то есть «вместо». Когда кто-то пытается удалить строку из представления, база не выполняет `DELETE`, а запускает код триггера. В нём мы обновляем настоящую таблицу.

Внутри триггера есть служебные имена: `OLD` — строка, которую пытались удалить, а `NEW` — строка, которую пытались вставить. Так устроен SQLite. В DuckDB триггеров нет, поэтому блок только показывает идею:

```sql
-- не запускается: в DuckDB нет триггеров (пример для SQLite)
CREATE TRIGGER delete
INSTEAD OF DELETE ON current_collections
FOR EACH ROW
BEGIN
    UPDATE collections SET deleted = 1 WHERE id = OLD.id;
END;
```

Лектор обратил внимание на важную деталь. Если в `UPDATE` забыть условие `WHERE id = OLD.id`, будут помечены удалёнными все строки таблицы. Условие связывает триггер с одной строкой.

Вторая сторона — вставка. Допустим, музей снова купил картину, которую когда-то удалил. Если просто вставить строку, получится дубль. Правильно сначала проверить: есть ли в таблице такой номер поступления (`accession number` — уникальный номер музея для каждого предмета)? Если есть, строка не создаётся, а флаг меняется обратно с 1 на 0. Если нет, добавляется новая строка. Для условия триггеру нужно слово `WHEN`:

```sql
-- не запускается: в DuckDB нет триггеров (пример для SQLite)
CREATE TRIGGER insert_when_exists
INSTEAD OF INSERT ON current_collections
FOR EACH ROW
WHEN NEW.accession_number IN (SELECT accession_number FROM collections)
BEGIN
    UPDATE collections SET deleted = 0 WHERE accession_number = NEW.accession_number;
END;
```

Это только одна из двух веток. Второй триггер, для новой строки, лектор оставил зрителям как домашнее задание.

> **Пояснение:** триггеры на представлениях есть в SQLite и PostgreSQL. В PostgreSQL простое представление над одной таблицей можно менять и без триггера. В DuckDB нет ни того, ни другого, поэтому правила записи мы пишем прямо в запросе к таблице.

Как сделать то же самое в DuckDB. Для удаления достаточно `UPDATE` на таблице. Для возврата подходит `INSERT ... ON CONFLICT DO UPDATE`: если номер поступления уже есть, новая строка не добавляется, а обновляется старая. Это одна команда вместо двух триггеров. Нужно только, чтобы у `accession_number` был `UNIQUE`: мы задали его при создании таблицы.

```sql
INSERT INTO collections (title, accession_number)
VALUES ('Farmers Working at Dawn', '56.257')
ON CONFLICT (accession_number) DO UPDATE SET deleted = 0;

SELECT id, title FROM current_collections ORDER BY id;
```

```text
┌───────┬─────────────────────────┐
│  id   │          title          │
│ int32 │         varchar         │
├───────┼─────────────────────────┤
│     1 │ Farmers Working at Dawn │
│     2 │ Imaginative Landscape   │
│     3 │ Profusion of Flowers    │
│     4 │ Peonies and Butterflies │
└───────┴─────────────────────────┘
```

Картина вернулась в представление, а новой строки не появилось: `id` остался прежним.

![Как удаление через представление превращается в UPDATE таблицы: DELETE по представлению, триггер INSTEAD OF, UPDATE флага deleted, строка исчезает из представления](/assets/harvard-cs50-sql/lec04-soft-delete.png)

Схема показывает путь запроса. Прямой `DELETE` по представлению заканчивается ошибкой. С триггером он превращается в `UPDATE` таблицы, и строка пропадает из представления.

## Итоги лекции

- Представление — это сохранённый запрос, который ведёт себя как таблица. Своих данных у него нет.
- `CREATE VIEW имя AS запрос` не выполняет запрос, а запоминает его. Выполняется запрос при каждом обращении.
- Представление упрощает чтение: три таблицы и два соединения прячутся за одним именем.
- Агрегирующее представление всегда показывает свежие значения, но каждый раз пересчитывает их.
- Временное представление живёт до закрытия соединения, а `CTE` — один запрос.
- Представление можно строить поверх другого представления.
- Среднее от средних не равно среднему по всем строкам: проверяйте, какой вопрос вы задаёте.
- Представление нельзя менять напрямую: нужно менять таблицы под ним.
- Скрыть столбец представлением можно, но защита работает только вместе с правами доступа.
- В SQLite триггер `INSTEAD OF` позволяет «изменять» представление через таблицу. В DuckDB это делают запросом к таблице, например через `ON CONFLICT`.

## Ключевые термины

| Термин | English | Значение |
|---|---|---|
| Представление | `view` | Сохранённый запрос, который ведёт себя как таблица |
| Виртуальная таблица | `virtual table` | Таблица без своих данных: строки считаются при обращении |
| Временное представление | `temporary view` | Представление, которое живёт до конца соединения |
| `CTE` | common table expression | Именованный запрос `WITH`, который живёт один запрос |
| Агрегатная функция | `aggregate function` | `AVG`, `MIN`, `MAX`: одно число на группу строк |
| Разбиение данных | `partitioning` | Несколько представлений по частям таблицы, например по году |
| Мягкое удаление | `soft delete` | Строку помечают флагом, а не удаляют |
| Триггер | `trigger` | Код, который база запускает при `INSERT`, `UPDATE` или `DELETE` |
| `INSTEAD OF` | `INSTEAD OF trigger` | Триггер, который выполняется вместо операции над представлением |
| `PII` | personally identifiable information | Персональные данные, по которым можно узнать человека |
| Принцип минимальных привилегий | `least privilege` | Человек получает только нужные ему данные |
| Управление доступом | `access control` | Правила, кто и что может делать с данными |

## Что это значит на практике

- Прячьте сложные соединения за представлением: аналитики пишут простой `SELECT`, а за схемой следит один человек.
- Перед сводным представлением спросите, нужны ли сырые строки. Если да, храните их, а среднее считайте в представлении.
- На больших таблицах следите за ценой: представление пересчитывается при каждом обращении. Если это дорого, нужна материализация.
- Для разовой работы используйте `CTE` или временное представление, чтобы не засорять схему.
- Не отдавайте аналитику таблицу с `PII`. Нужны права доступа или копия данных без лишних столбцов.
- Для записи через представление пишите в таблицу. В DuckDB для «вставить или обновить» берите `ON CONFLICT`.
- Давайте представлениям имена, по которым понятно содержимое: `books_2022`, а не `2022`.

## Практика

Запустите `duckdb` в терминале и повторите блоки лекции по порядку. Все задания продолжают ту же сессию: таблицы `books`, `authors`, `authored`, `ratings` и представление `average_book_ratings` уже есть. Задания 3 и 4 — на Python с пакетом `duckdb`.

### Задание 1. Средняя оценка автора

Создайте представление `author_ratings`: имя автора и средняя оценка всех его книг (по всем оценкам, округлить до двух знаков). Выведите авторов от лучшей оценки к худшей. Первая строка результата — `Gauz`, `4.5`.

<details>
<summary>Решение</summary>

```sql
CREATE VIEW author_ratings AS
SELECT a.name, ROUND(AVG(r.rating), 2) AS rating
FROM authors AS a
JOIN authored AS ad ON a.id = ad.author_id
JOIN ratings AS r ON r.book_id = ad.book_id
GROUP BY a.name;

SELECT * FROM author_ratings ORDER BY rating DESC, name;
```

```text
┌──────────────────┬────────┐
│       name       │ rating │
│     varchar      │ double │
├──────────────────┼────────┤
│ Gauz             │    4.5 │
│ Eva Baltasar     │    4.2 │
│ Fernanda Melchor │    4.0 │
│ Olga Tokarczuk   │   3.67 │
│ Han Kang         │    2.5 │
└──────────────────┴────────┘
```

Представление строится на трёх таблицах. У Fernanda Melchor две книги, и её среднее считается по всем семи оценкам обеих книг.

</details>

### Задание 2. Книги выше среднего через CTE

Выведите книги, у которых средняя оценка выше, чем среднее по всем книгам. Используйте `CTE`, которую запрос вызывает дважды: в `FROM` и в подзапросе. Ожидаются три книги, первой идёт `Standing Heavy`.

<details>
<summary>Решение</summary>

```sql
WITH per_book AS (
    SELECT title, ROUND(AVG(rating), 2) AS rating
    FROM ratings
    JOIN books ON ratings.book_id = books.id
    GROUP BY title
)
SELECT title, rating
FROM per_book
WHERE rating > (SELECT AVG(rating) FROM per_book)
ORDER BY rating DESC, title;
```

```text
┌──────────────────┬────────┐
│      title       │ rating │
│     varchar      │ double │
├──────────────────┼────────┤
│ Hurricane Season │    4.5 │
│ Standing Heavy   │    4.5 │
│ Boulder          │    4.2 │
└──────────────────┴────────┘
```

`CTE` `per_book` посчитана одним блоком, а используется дважды. Без `CTE` пришлось бы копировать подзапрос.

</details>

### Задание 3. Представление на каждый год

Напишите Python-скрипт: он берёт из таблицы `books` все годы и создаёт для каждого представление `books_<год>` с `id` и названием. Потом выведите названия для каждого года. Ожидаются три года, по две книги.

<details>
<summary>Решение</summary>

```python
# Задание 3: по одному представлению на каждый год, в цикле.
import duckdb

con = duckdb.connect()
con.sql("CREATE TABLE books (id INTEGER, title VARCHAR, year INTEGER)")
con.sql("""
    INSERT INTO books VALUES
        (1, 'Boulder', 2023), (4, 'Standing Heavy', 2023),
        (14, 'Paradais', 2022), (15, 'Hurricane Season', 2022),
        (74, 'The White Book', 2021), (78, 'Flights', 2021)
""")

years = [row[0] for row in con.sql("SELECT DISTINCT year FROM books ORDER BY year").fetchall()]
for year in years:
    # год — число из самой базы, поэтому f-строка здесь безопасна
    con.sql(f"CREATE VIEW books_{year} AS SELECT id, title FROM books WHERE year = {year}")

for year in years:
    print(year, con.sql(f"SELECT title FROM books_{year} ORDER BY id").fetchall())
```

```text
2021 [('The White Book',), ('Flights',)]
2022 [('Paradais',), ('Hurricane Season',)]
2023 [('Boulder',), ('Standing Heavy',)]
```

Цикл избавляет от трёх одинаковых `CREATE VIEW`. Год берётся из самой базы, и это число. А строку от пользователя так подставлять в запрос нельзя.

</details>

### Задание 4. Мягкое удаление без триггеров

Напишите функции `soft_delete` и `add` для таблицы `collections` и представления `current_collections`. `soft_delete` ставит `deleted = 1`. `add` добавляет новую запись, а если номер поступления уже есть, возвращает старую. Ожидается, что после возврата строк в таблице не прибавилось.

<details>
<summary>Решение</summary>

```python
# Задание 4: мягкое удаление и возврат записи без триггеров.
import duckdb

con = duckdb.connect()
con.sql("CREATE SEQUENCE collections_id START 1")
con.sql("""
    CREATE TABLE collections (
        id INTEGER PRIMARY KEY DEFAULT nextval('collections_id'),
        title VARCHAR,
        accession_number VARCHAR UNIQUE,
        deleted INTEGER DEFAULT 0
    )
""")
con.sql("""
    INSERT INTO collections (title, accession_number) VALUES
        ('Farmers Working at Dawn', '56.257'),
        ('Imaginative Landscape', '56.496'),
        ('Profusion of Flowers', '56.257b')
""")
con.sql("""
    CREATE VIEW current_collections AS
    SELECT id, title, accession_number FROM collections WHERE deleted = 0
""")


def current():
    return [r[0] for r in con.sql("SELECT title FROM current_collections ORDER BY id").fetchall()]


def soft_delete(accession_number):
    con.execute("UPDATE collections SET deleted = 1 WHERE accession_number = ?", [accession_number])


def add(title, accession_number):
    # Нет такого номера: новая строка. Номер есть: вернуть строку (deleted = 0).
    con.execute(
        """INSERT INTO collections (title, accession_number) VALUES (?, ?)
           ON CONFLICT (accession_number) DO UPDATE SET deleted = 0""",
        [title, accession_number],
    )


print("Сначала:      ", current())
soft_delete("56.496")
print("После удаления:", current())
add("Imaginative Landscape", "56.496")
print("После возврата:", current())
add("Peonies and Butterflies", "56.100")
print("Новая запись:  ", current())
print("Всего строк в таблице:", con.sql("SELECT COUNT(*) FROM collections").fetchone()[0])
```

```text
Сначала:       ['Farmers Working at Dawn', 'Imaginative Landscape', 'Profusion of Flowers']
После удаления: ['Farmers Working at Dawn', 'Profusion of Flowers']
После возврата: ['Farmers Working at Dawn', 'Imaginative Landscape', 'Profusion of Flowers']
Новая запись:   ['Farmers Working at Dawn', 'Imaginative Landscape', 'Profusion of Flowers', 'Peonies and Butterflies']
Всего строк в таблице: 4
```

После `soft_delete` картины нет в представлении, после `add` с тем же номером она вернулась. Новая запись с другим номером добавила четвёртую строку. Всего в таблице четыре строки: дубля нет.

</details>

## Вопросы для самопроверки

1. Почему представление почти не занимает места на диске и всегда показывает свежие данные?

<details>
<summary>Ответ</summary>

В представлении хранится только текст запроса. Строки берутся из таблиц при каждом обращении, поэтому новые данные видны сразу. Цена — запрос выполняется каждый раз заново.

</details>

2. Когда лучше взять временное представление, а когда `CTE`?

<details>
<summary>Ответ</summary>

Временное представление нужно, если вы обратитесь к нему несколько раз за сеанс. `CTE` подходит для одного запроса, особенно если подзапрос используется дважды или хочется дать ему имя. Оба варианта не оставляют следов в схеме.

</details>

3. Почему нельзя написать `UPDATE` или `DELETE` по представлению, и как это обойти?

<details>
<summary>Ответ</summary>

У представления нет своих данных, оно собирает их из таблиц, и база не знает, какую именно строку менять. Обход: менять таблицы под ним. В SQLite для этого есть триггер `INSTEAD OF`, в DuckDB — обычный запрос к таблице.

</details>

4. Достаточно ли представления, чтобы скрыть персональные данные от аналитика?

<details>
<summary>Ответ</summary>

Нет. Если у аналитика есть доступ к таблице под представлением, он прочитает скрытые столбцы напрямую. Нужны права доступа (в PostgreSQL `GRANT` и `REVOKE`) или копия данных без лишних столбцов.

</details>

5. Почему среднее от средних оценок по книгам может отличаться от среднего по всем оценкам года?

<details>
<summary>Ответ</summary>

В среднем от средних каждая книга весит одинаково, сколько бы у неё ни было оценок. В среднем по всем оценкам книга с большим числом оценок весит больше. Нужный способ зависит от вопроса.

</details>

Предыдущая: [Запись данных: INSERT, UPDATE, DELETE](/lecture-summaries/data/harvard-cs50-sql/03-writing/). Следующая: [Оптимизация: индексы, транзакции и блокировки](/lecture-summaries/data/harvard-cs50-sql/05-optimizing/).
