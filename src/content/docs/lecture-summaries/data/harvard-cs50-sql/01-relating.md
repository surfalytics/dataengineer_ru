---
title: "CS50 SQL, лекция 1: Связи между таблицами: ключи, JOIN"
head:
  - tag: title
    content: "Ключи и JOIN в SQL: лекция CS50 SQL | Инжиниринг Данных"
description: "Конспект лекции 1 курса CS50 SQL (Harvard) на русском: связи между таблицами, первичный и внешний ключ, подзапросы, JOIN, UNION и GROUP BY."
sidebar:
  order: 1
  label: "1. Связи между таблицами: ключи, JOIN"
tags:
  - lectures
  - sql
---

**Главная мысль:** когда данных много, их раскладывают по нескольким таблицам (`table`) и связывают ключами. Ключ — это «имя» строки (`row`): по нему одна таблица ссылается на строку другой. Ответ на вопрос потом собирают из нескольких таблиц тремя способами: вложенным запросом (`subquery`), соединением таблиц (`JOIN`) и операциями над результатами запросов (`query`).

🎬 [Видео лекции](https://www.youtube.com/watch?v=_2t18Hy9Z0Y) (1 ч 42 мин) · [Слайды](https://cs50.harvard.edu/sql/notes/1/) · Лектор: Carter Zenke

## О чём лекция

Прошлая лекция учила писать запросы (`query`) к одной таблице: её [конспект](/lecture-summaries/data/harvard-cs50-sql/00-querying/) стоит прочитать до этой страницы. В настоящей базе таблиц много: авторы, книги, издательства, оценки. Эта лекция отвечает на два вопроса. Как задать связи (`relationship`) между таблицами, чтобы данные не повторялись? И как собрать ответ из нескольких таблиц?

Темы лекции:

- какие бывают связи между таблицами и как их рисуют;
- первичный ключ (`primary key`), внешний ключ (`foreign key`) и связующая таблица (`junction table`);
- подзапросы (`subquery`) и оператор `IN`;
- соединение таблиц (`JOIN`) и его виды;
- операции над множествами (`set operations`): `UNION`, `INTERSECT`, `EXCEPT`;
- группы: `GROUP BY` и `HAVING`.

Лекция идёт на SQLite с базой книг из списка Международной Букеровской премии. Мы повторяем всё в DuckDB и берём свои данные: 8 книг, 6 авторов, 3 переводчика и 3 издательства. Запросы на `SQL` (язык запросов к базам данных) те же. Результаты показаны простой таблицей, а не рамкой, которую рисует `duckdb`. Блоки с кодом SQL на странице идут по порядку, и первым нужно выполнить блок с данными.

<details>
<summary>Данные для примеров (выполните этот блок первым)</summary>

```sql
CREATE TABLE publishers (
    id INTEGER PRIMARY KEY,
    publisher VARCHAR
);
CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    title VARCHAR,
    publisher_id INTEGER REFERENCES publishers (id)
);
CREATE TABLE authors (id INTEGER PRIMARY KEY, name VARCHAR);
CREATE TABLE translators (id INTEGER PRIMARY KEY, name VARCHAR);
CREATE TABLE authored (
    author_id INTEGER REFERENCES authors (id),
    book_id INTEGER REFERENCES books (id)
);
CREATE TABLE translated (
    translator_id INTEGER REFERENCES translators (id),
    book_id INTEGER REFERENCES books (id)
);
CREATE TABLE ratings (
    book_id INTEGER REFERENCES books (id),
    rating INTEGER
);

INSERT INTO publishers VALUES
    (5, 'Northwind Press'), (12, 'Harbor Books'), (33, 'Lantern House');
INSERT INTO books VALUES
    (1, 'Stone Garden', 5), (2, 'Winter Atlas', 5), (3, 'Heavy Water', 12),
    (4, 'Salt Roads', 33), (5, 'Quiet Party', 12), (6, 'Quiet Party', 33),
    (7, 'Sand Letters', 5), (8, 'Paper Moon', 12);
INSERT INTO authors VALUES
    (10, 'Eva Marsh'), (11, 'Han Seo'), (13, 'Olga Reiter'),
    (14, 'Laurent Vidal'), (15, 'Ngozi Ade'), (16, 'Fernanda Roa');
INSERT INTO translators VALUES
    (1, 'Sophie Hale'), (2, 'Margaret Cole'), (3, 'Ngozi Ade');
INSERT INTO authored VALUES
    (10, 1), (11, 2), (13, 2), (16, 3), (13, 4),
    (14, 5), (15, 6), (16, 7), (11, 8);
INSERT INTO translated VALUES (1, 3), (2, 3), (1, 7), (2, 4), (3, 6);
INSERT INTO ratings VALUES
    (1, 4), (1, 5), (1, 4), (2, 3), (2, 4), (3, 5), (3, 4), (3, 5), (3, 4),
    (4, 3), (4, 3), (4, 2), (5, 4), (5, 5), (6, 2), (6, 3), (7, 4), (7, 4), (7, 5);

CREATE TABLE sea_lions (id INTEGER PRIMARY KEY, name VARCHAR);
CREATE TABLE migrations (id INTEGER, distance INTEGER, days INTEGER);
INSERT INTO sea_lions VALUES
    (101, 'Ayah'), (102, 'Spot'), (103, 'Tiger'),
    (104, 'Mabel'), (105, 'Rick'), (106, 'Jolee');
INSERT INTO migrations VALUES
    (101, 1000, 107), (102, 1531, 56), (103, 1370, 37), (104, 1622, 62),
    (105, 1491, 58), (201, 2723, 82), (202, 1571, 52);
```

</details>

![Диаграмма базы: издательства, книги, авторы, переводчики и оценки со связями «один ко многим»](/assets/harvard-cs50-sql/lec01-er-diagram.png)

Так выглядит наша база целиком. Она понадобится на всех этапах лекции: от идеи связи до соединения таблиц.

## Таблицы и связи

▶ [00:17](https://youtu.be/_2t18Hy9Z0Y?t=17)

Если в базе одна таблица, ответ на любой вопрос лежит в одной строке. В базе из нескольких таблиц данные разложены по темам: отдельно авторы, отдельно книги. Такую базу называют реляционной базой данных (`relational database`): в ней несколько таблиц (`table`) из строк (`row`) и столбцов (`column`), и между таблицами есть связи. Запрос (`query`) на `SQL` теперь может брать данные из нескольких таблиц сразу. Посмотреть, что лежит в базе, можно командой `SHOW TABLES` (в SQLite для этого служит команда `.tables`):

```sql
SHOW TABLES;
```

```text
name
authored
authors
books
migrations
publishers
ratings
sea_lions
translated
translators
```

### Первая попытка: связать таблицы по порядку строк

Допустим, у нас две таблицы: `authors` с одним столбцом `name` и `books` с одним столбцом `title`. Как узнать, кто что написал? Можно просто договориться: первая строка авторов соответствует первой строке книг, вторая — второй. Но стоит добавить строку в одну таблицу и забыть о другой, и всё сдвигается. Порядок строк в таблице ничего не значит, а сами таблицы не знают друг о друге.

### Вторая попытка: одна таблица «автор — книга»

Можно вернуться к одной таблице, где рядом стоят автор и книга. Пока у каждого автора одна книга, всё работает. Но Olga Reiter написала две книги, и её имя записано дважды. Будь у неё пять книг, имя повторилось бы пять раз. Это дублирование: данные занимают лишнее место, а чтобы исправить имя, нужно найти и поправить все копии. Способ убрать дубли называется нормализацией (`normalization`), ему посвящена [следующая лекция](/lecture-summaries/data/harvard-cs50-sql/02-designing/). Сейчас важнее другое: нужен способ связать строку одной таблицы со строкой другой.

### Какие бывают связи

Связь (`relationship`) описывает, сколько строк одной сущности (`entity`) может соответствовать строке другой. Сущность — это то, что хранит таблица: автор, книга, издательство. Видов связи три.

| Вид | Что значит | Пример |
|---|---|---|
| «один к одному» (`one-to-one`) | Строке соответствует ровно одна строка другой таблицы | Один автор написал одну книгу, и у книги один автор |
| «один ко многим» (`one-to-many`) | Одной строке соответствует много строк другой таблицы | У автора две книги. У книги три оценки |
| «многие ко многим» (`many-to-many`) | С обеих сторон может быть много | У автора две книги, а у одной из книг два автора |

Вид связи не задан природой данных: его выбирает тот, кто проектирует базу. «Один автор — одна книга» легко придумать, но в жизни такая связь быстро ломается: авторы пишут много, а книги пишут вместе. Поэтому для авторов и книг нужна связь «многие ко многим».

## Диаграмма «сущность — связь»

▶ [08:23](https://youtu.be/_2t18Hy9Z0Y?t=503)

Связи удобно рисовать. Для этого служит диаграмма «сущность — связь» (`ER diagram`). Каждый прямоугольник на ней — сущность. Линия между прямоугольниками — связь, и на линии часто подписан глагол: «написал», «издал», «перевёл». Выше мы показали упрощённый вариант для нашей базы: на нём подписаны только столбцы и связи «один ко многим».

Концы линий рисуют в нотации «вороньей лапки» (`crow's foot notation`). Знаков всего три.

| Знак у конца линии | Что значит |
|---|---|
| Кружок | Ноль: связанной строки может не быть |
| Чёрточка поперёк линии | Один: связанная строка обязательна |
| Три расходящиеся линии, «лапка» | Много |

Знаки можно складывать: кружок и лапка значат «ноль или много», чёрточка и лапка — «один или много». Читать нужно от сущности к сущности, глядя на знак у дальнего конца линии. Так, в диаграмме лекции автор пишет «одну или много» книг, а у книги «один или много» авторов: это связь «многие ко многим». У книги может не быть переводчика: связь с переводчиками «ноль или много». А переводчик перевёл «одну или много» книг: иначе он не был бы переводчиком.

**Вопрос из зала:** как заранее узнать, какие связи будут между таблицами? Ответ лектора: это решает тот, кто проектирует базу. Хотите ли вы, чтобы автор мог написать только одну книгу или несколько, — ваше решение. Если вы получили чужую базу, попросите у владельцев такую диаграмму: она сразу показывает таблицы и связи между ними.

## Ключи

▶ [13:35](https://youtu.be/_2t18Hy9Z0Y?t=815)

Остался вопрос, как записать связь в таблицах. Ответ — ключи (`key`).

### Зачем нужен ключ

Лектор играет библиотекаря. Читатель просит книгу «The Birthday Party», а таких книг две: у разных авторов. Читатель называет автора, но книга есть в твёрдом и мягком переплёте. Переплёт выбран, но есть ещё первое и второе издание. Каждый ответ сужает выбор, но не заканчивает его. Жизнь библиотекаря стала бы проще, если бы читатель назвал один номер. У каждой книги такой номер есть: это `ISBN`. В нашей базе та же ситуация: у двух книг одинаковое название, и по названию их не различить.

```sql
SELECT id, title, publisher_id
FROM books
WHERE title = 'Quiet Party';
```

```text
id | title       | publisher_id
5  | Quiet Party | 12
6  | Quiet Party | 33
```

### Первичный ключ

Первичный ключ (`primary key`) — это столбец (`column`), значение которого однозначно определяет строку. В нём нет повторов: по значению ключа находится одна и только одна строка. Название книги на роль ключа не годится, а `ISBN` годится. Так же можно выдать номер автору, издателю и переводчику. В нашей базе это столбец `id` в каждой таблице, он объявлен как `PRIMARY KEY`. Ключ не обязан нести смысл: от него нужна только уникальность.

### Внешний ключ и связь «один ко многим»

Внешний ключ (`foreign key`) — это столбец, в который записано значение первичного ключа из другой таблицы. В таблице `ratings` есть столбец `book_id`. Для `ratings` он внешний, а в таблице `books` то же значение — первичный ключ `id`. Чтобы найти все оценки книги «Heavy Water», достаточно узнать её `id` (у нас он равен 3) и выбрать строки `ratings` с таким `book_id`:

```sql
SELECT rating
FROM ratings
WHERE book_id = 3
ORDER BY rating;
```

```text
rating
4
4
5
5
```

Это связь «один ко многим»: одна строка в `books` и несколько строк в `ratings`. Внешний ключ всегда стоит в таблице на стороне «многих».

Ключи — не просто договорённость. Если объявить их как ограничения (`constraint`), база сама следит за ними: внешний ключ не даёт сослаться на книгу, которой нет, а первичный не даёт завести две книги с одним номером. Подробно ограничения разбирает [следующая лекция](/lecture-summaries/data/harvard-cs50-sql/02-designing/). Вот как это выглядит из Python:

```python
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE books (id INTEGER PRIMARY KEY, title VARCHAR)")
con.execute("""
    CREATE TABLE ratings (
        book_id INTEGER REFERENCES books (id),
        rating INTEGER
    )
""")
con.execute("INSERT INTO books VALUES (1, 'Stone Garden'), (2, 'Winter Atlas')")
con.execute("INSERT INTO ratings VALUES (1, 5), (1, 4), (2, 3)")


def try_sql(label, sql):
    # Выполняем команду и показываем, что ответила база
    try:
        con.execute(sql)
        print(label, "-> ok")
    except duckdb.ConstraintException as e:
        print(label, "->", type(e).__name__)
        print("   ", str(e).splitlines()[0])


try_sql("оценка для книги 1", "INSERT INTO ratings VALUES (1, 3)")
try_sql("оценка для книги 99", "INSERT INTO ratings VALUES (99, 3)")
try_sql("вторая книга с id 1", "INSERT INTO books VALUES (1, 'Another')")

rows = con.execute(
    "SELECT rating FROM ratings WHERE book_id = ? ORDER BY rating", [1]
).fetchall()
print("оценки книги 1:", [r[0] for r in rows])
```

```text
оценка для книги 1 -> ok
оценка для книги 99 -> ConstraintException
    Constraint Error: Violates foreign key constraint because key "id: 99" does not exist in the referenced table
вторая книга с id 1 -> ConstraintException
    Constraint Error: Duplicate key "id: 1" violates primary key constraint.
оценки книги 1: [3, 4, 5]
```

Первая оценка для книги 1 прошла. Вторая попытка сослалась на книгу 99, которой нет, и получила ошибку внешнего ключа. Третья пыталась создать вторую книгу с `id` 1 и получила ошибку первичного ключа.

### Какой ключ выбрать

Лектор спрашивает: чем плох `ISBN` в роли ключа? Он состоит из 13 цифр и четырёх дефисов, то есть из 17 символов. Если считать по одному байту на символ, это 17 байт на каждую строку, а ключ повторяется во многих таблицах. На миллионах книг это заметное место. Если убрать дефисы и хранить `ISBN` как число, пропадёт ведущий ноль, и ключ перестанет быть уникальным.

Выход — завести свой номер: 1, 2, 3. Важно только, чтобы номер был уникален и не использовался повторно. «Heavy Water» может иметь `id` 3 или 74, это неважно. Короткое число занимает мало места и лучше подходит для внешнего ключа.

> **Пояснение:** такой номер, который выдаёт сама база и который не несёт смысла в данных, называют искусственным ключом (`surrogate key`). Ключ, который взят из самих данных, как `ISBN`, называют естественным. В хранилищах данных искусственные ключи используют почти всегда.

### Связующая таблица и связь «многие ко многим»

С одной связью «один ко многим» мы справились. Авторы и книги связаны иначе: у книги может быть несколько авторов, а у автора несколько книг. Одного внешнего ключа не хватит: в какую таблицу его положить? Решение — отдельная связующая таблица (`junction table`) с двумя внешними ключами: `author_id` и `book_id`. Каждая её строка — один факт: «автор 13 написал книгу 4».

Чтобы по такой строке узнать имя автора и название книги, нужно заглянуть в две другие таблицы. Работы больше, но взамен мы решили главную проблему: автор и книга связаны без дублирования данных. Тот же приём работает для переводчиков: таблица `translated` связывает `translators` и `books`.

**Вопрос из зала:** как записать книгу с тремя авторами? Ответ лектора: в связующей таблице у книги будет три строки, и один и тот же `book_id` повторится три раза. Это нормально: во внешнем ключе значения могут повторяться. А в первичном ключе другой таблицы каждое значение должно быть единственным. В нашей `authored` книга 2 встречается дважды, потому что у неё два автора.

### Что ещё спрашивали про ключи

- Может ли `author_id` равняться `book_id`? Да. Столбец `author_id` ссылается только на `authors`, а `book_id` только на `books`, поэтому одинаковые числа не путаются.
- Не раздует ли много таблиц базу? Немного места таблицы займут, но взамен в таблицу автора можно добавить год рождения и город без копирования. Лишнюю работу берут на себя запросы: о них дальше.
- Можно ли менять `id`? Можно, но опасно: легко сделать его неуникальным или присвоить чужое значение. Поэтому `id` почти не меняют. Часто пользователь вообще не видит их, и они нужны только запросам.

## Подзапросы

▶ [26:35](https://youtu.be/_2t18Hy9Z0Y?t=1595)

Теперь научимся доставать данные из связанных таблиц. Первый приём — подзапрос (`subquery`), он же вложенный запрос: один запрос в скобках внутри другого. Сначала выполняется самый внутренний запрос, его результат попадает во внешний.

### Идея: запрос внутри запроса

Нужны книги издательства «Northwind Press». Название издательства лежит в `publishers`, а в `books` есть только `publisher_id`. Вручную — это два шага. Сначала узнаём номер издательства:

```sql
SELECT id
FROM publishers
WHERE publisher = 'Northwind Press';
```

```text
id
5
```

Потом ищем книги с этим номером:

```sql
SELECT title
FROM books
WHERE publisher_id = 5
ORDER BY title;
```

```text
title
Sand Letters
Stone Garden
Winter Atlas
```

Что плохо? Число 5 мы вписали руками: его надо помнить и каждый раз подставлять, а если номер изменится, запрос сломается. Лучше, чтобы база нашла его сама. Для этого первый запрос подставляют во второй вместо числа:

```sql
SELECT title
FROM books
WHERE publisher_id = (
    SELECT id
    FROM publishers
    WHERE publisher = 'Northwind Press'
)
ORDER BY title;
```

```text
title
Sand Letters
Stone Garden
Winter Atlas
```

Результат тот же, но в запросе нет «магического» числа. Отступ в четыре пробела не требуется языком: так принято, чтобы видеть, какой запрос вложен в какой. Хороший стиль — переносить строку там, где запрос становится длинным, и сдвигать вложенный запрос.

Внешний запрос зависит от внутреннего. Если издательства с таким названием нет, внутренний запрос ничего не вернёт, и внешний тоже вернёт пустой результат:

```sql
SELECT title
FROM books
WHERE publisher_id = (
    SELECT id
    FROM publishers
    WHERE publisher = 'No Such Press'
);
```

```text
title
```

Подзапрос подходит и для агрегатных функций (`aggregate function`). Так выглядит средняя оценка книги, если известно только название:

```sql
SELECT ROUND(AVG(rating), 2) AS average_rating
FROM ratings
WHERE book_id = (
    SELECT id
    FROM books
    WHERE title = 'Heavy Water'
);
```

```text
average_rating
4.5
```

Внутренний запрос переводит название в `id`, внешний считает среднее по оценкам с этим `id`.

### Цепочка через связующую таблицу

Подзапросы работают и со связью «многие ко многим». Вопрос: кто написал «Salt Roads»? Путь такой: по названию найти `id` книги, по `id` книги найти `author_id` в `authored`, по `author_id` найти имя в `authors`. Каждый шаг становится запросом, и каждый следующий оборачивает предыдущий.

![Три шага вложенного запроса: из названия книги в id, затем в author_id, затем в имя автора](/assets/harvard-cs50-sql/lec01-subquery-chain.png)

Диаграмму читайте слева направо: так считает база. Запрос пишется наоборот: внешний — первым, а самый глубокий — внутри.

```sql
SELECT name
FROM authors
WHERE id = (
    SELECT author_id
    FROM authored
    WHERE book_id = (
        SELECT id
        FROM books
        WHERE title = 'Salt Roads'
    )
);
```

```text
name
Olga Reiter
```

Запрос длинный, и лектор сам признаёт, что вложенность неудобна. Дальше мы увидим `JOIN`, который делает то же короче.

### IN, когда значений несколько

Что если внутренний запрос вернёт не одно значение, а несколько? В нашей базе две книги «Quiet Party», и их авторы разные. Для такого случая есть оператор `IN`: «значение входит в этот набор». Его пишут вместо `=`.

```sql
SELECT name
FROM authors
WHERE id IN (
    SELECT author_id
    FROM authored
    WHERE book_id IN (
        SELECT id
        FROM books
        WHERE title = 'Quiet Party'
    )
)
ORDER BY name;
```

```text
name
Laurent Vidal
Ngozi Ade
```

Второй пример: книги автора, у которого их две. Внутренний запрос по имени автора возвращает одно значение, поэтому для него хватает `=`. Запрос по `authored` возвращает несколько `book_id`, и для него нужен `IN`.

```sql
SELECT title
FROM books
WHERE id IN (
    SELECT book_id
    FROM authored
    WHERE author_id = (
        SELECT id
        FROM authors
        WHERE name = 'Fernanda Roa'
    )
)
ORDER BY title;
```

```text
title
Heavy Water
Sand Letters
```

Правило такое. Если вы уверены, что значение одно, ставьте `=`. Если значений может быть несколько, ставьте `IN`. Перепутать их — типичная ошибка: названия книг повторяются, имена тоже могут совпасть, и `=` ломается, когда подзапрос внезапно возвращает две строки.

> **Пояснение:** SQLite из лекции в таком случае молча берёт первую строку и не сообщает об ошибке. DuckDB честнее: он останавливает запрос с ошибкой. Вот эта разница на практике:

```python
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE authors (id INTEGER, name VARCHAR)")
con.execute("CREATE TABLE books (id INTEGER, title VARCHAR)")
con.execute("CREATE TABLE authored (author_id INTEGER, book_id INTEGER)")
con.execute("INSERT INTO authors VALUES (14, 'Laurent Vidal'), (15, 'Ngozi Ade')")
# Две разные книги с одним названием
con.execute("INSERT INTO books VALUES (5, 'Quiet Party'), (6, 'Quiet Party')")
con.execute("INSERT INTO authored VALUES (14, 5), (15, 6)")

inner = """
    SELECT author_id FROM authored
    WHERE book_id IN (SELECT id FROM books WHERE title = 'Quiet Party')
"""
with_equals = f"SELECT name FROM authors WHERE id = ({inner})"
with_in = f"SELECT name FROM authors WHERE id IN ({inner}) ORDER BY name"

try:
    con.execute(with_equals).fetchall()
except duckdb.Error as e:
    print("со знаком =:", type(e).__name__)
    print("   ", str(e).splitlines()[0])

print("с IN:", [r[0] for r in con.execute(with_in).fetchall()])
```

```text
со знаком =: InvalidInputException
    Invalid Input Error: More than one row returned by a subquery used as an expression - scalar subqueries can only return a single row.
с IN: ['Laurent Vidal', 'Ngozi Ade']
```

## Соединение таблиц

▶ [55:47](https://youtu.be/_2t18Hy9Z0Y?t=3347)

Второй способ собрать данные из нескольких таблиц — соединение таблиц (`JOIN`). Оно приклеивает к строке одной таблицы подходящую строку другой, и получается одна широкая таблица. Подзапрос отвечает на вопрос «какие строки выбрать», а `JOIN` показывает столбцы обеих таблиц рядом.

### Данные: морские львы

Лектор берёт новые данные: исследователи следят за морскими львами, которые плывут вдоль побережья Калифорнии. В таблице `sea_lions` лежат номер и имя животного. В таблице `migrations` лежат номер, пройденное расстояние и число дней в пути. Номер написан на метке, которую исследователи крепят к животному: это их собственный первичный ключ. Таблицы совпадают не полностью: часть львов ещё не отслеживают, а в `migrations` остались номера тех, кого уже нет в списке.

```sql
SELECT * FROM sea_lions ORDER BY id;
```

```text
id  | name
101 | Ayah
102 | Spot
103 | Tiger
104 | Mabel
105 | Rick
106 | Jolee
```

```sql
SELECT * FROM migrations ORDER BY id;
```

```text
id  | distance | days
101 | 1000     | 107
102 | 1531     | 56
103 | 1370     | 37
104 | 1622     | 62
105 | 1491     | 58
201 | 2723     | 82
202 | 1571     | 52
```

### Обычный JOIN

Чтобы объединить таблицы, нужно сказать SQL две вещи: какую таблицу присоединить и по каким столбцам сравнивать строки. Это делает ключевое слово `ON`:

```sql
SELECT *
FROM sea_lions
JOIN migrations ON migrations.id = sea_lions.id
ORDER BY sea_lions.id;
```

```text
id  | name  | id  | distance | days
101 | Ayah  | 101 | 1000     | 107
102 | Spot  | 102 | 1531     | 56
103 | Tiger | 103 | 1370     | 37
104 | Mabel | 104 | 1622     | 62
105 | Rick  | 105 | 1491     | 58
```

В результате два столбца `id`: по одному из каждой таблицы. Строка Jolee пропала, потому что в `migrations` нет её номера. Строки с номерами 201 и 202 тоже пропали: в `sea_lions` их нет. Такой `JOIN` называется `INNER JOIN` (внутреннее соединение): он оставляет только совпавшие строки. Это вид по умолчанию: слово `JOIN` без уточнений значит именно его.

### LEFT, RIGHT и FULL JOIN

Часто терять строки не хочется. Для этого есть внешние соединения, `OUTER JOIN` (соединение, которое оставляет и несовпавшие строки). Их три: `LEFT JOIN`, `RIGHT JOIN` и `FULL JOIN`. Слова «левая» и «правая» тут не про экран: левая таблица — та, что названа первой, перед словом `JOIN`, а правая — та, что после него.

- `LEFT JOIN` сохраняет все строки левой таблицы.
- `RIGHT JOIN` сохраняет все строки правой.
- `FULL JOIN` сохраняет строки обеих таблиц.

Если у строки нет пары, недостающие столбцы заполняются значением `NULL` (значения нет).

![Таблица: какие строки остаются при JOIN, LEFT JOIN, RIGHT JOIN и FULL JOIN](/assets/harvard-cs50-sql/lec01-join-kinds.png)

В таблице три группы строк: только в `sea_lions`, в обеих таблицах, только в `migrations`. Каждая строка таблицы показывает, какие группы остаются после соединения.

С `LEFT JOIN` остаётся Jolee, а расстояние у неё `NULL`:

```sql
SELECT *
FROM sea_lions
LEFT JOIN migrations ON migrations.id = sea_lions.id
ORDER BY sea_lions.id;
```

```text
id  | name  | id   | distance | days
101 | Ayah  | 101  | 1000     | 107
102 | Spot  | 102  | 1531     | 56
103 | Tiger | 103  | 1370     | 37
104 | Mabel | 104  | 1622     | 62
105 | Rick  | 105  | 1491     | 58
106 | Jolee | NULL | NULL     | NULL
```

С `RIGHT JOIN` остаются безымянные номера 201 и 202, а имя у них `NULL`:

```sql
SELECT *
FROM sea_lions
RIGHT JOIN migrations ON migrations.id = sea_lions.id
ORDER BY migrations.id;
```

```text
id   | name  | id  | distance | days
101  | Ayah  | 101 | 1000     | 107
102  | Spot  | 102 | 1531     | 56
103  | Tiger | 103 | 1370     | 37
104  | Mabel | 104 | 1622     | 62
105  | Rick  | 105 | 1491     | 58
NULL | NULL  | 201 | 2723     | 82
NULL | NULL  | 202 | 1571     | 52
```

`FULL JOIN` показывает всё сразу:

```sql
SELECT *
FROM sea_lions
FULL JOIN migrations ON migrations.id = sea_lions.id
ORDER BY coalesce(sea_lions.id, migrations.id);
```

```text
id   | name  | id   | distance | days
101  | Ayah  | 101  | 1000     | 107
102  | Spot  | 102  | 1531     | 56
103  | Tiger | 103  | 1370     | 37
104  | Mabel | 104  | 1622     | 62
105  | Rick  | 105  | 1491     | 58
106  | Jolee | NULL | NULL     | NULL
NULL | NULL  | 201  | 2723     | 82
NULL | NULL  | 202  | 1571     | 52
```

Если соединений несколько, правило то же: первая таблица слева, а результат первого соединения становится левой таблицей для следующего. Результат любого `JOIN` — это временная таблица, результат запроса (`result set`). Она живёт, пока выполняется запрос, и в базе не сохраняется.

### NATURAL JOIN и столбцы с разными именами

Когда в обеих таблицах есть столбцы с одинаковым именем, условие `ON` можно опустить. `NATURAL JOIN` сам сравнит столбцы с одним именем и оставит один столбец вместо двух:

```sql
SELECT *
FROM sea_lions
NATURAL JOIN migrations
ORDER BY id;
```

```text
id  | name  | distance | days
101 | Ayah  | 1000     | 107
102 | Spot  | 1531     | 56
103 | Tiger | 1370     | 37
104 | Mabel | 1622     | 62
105 | Rick  | 1491     | 58
```

Этот столбец можно задать явно: `USING (id)` даёт тот же результат и показывает, по чему идёт соединение. Если столбцы называются по-разному, возвращайтесь к `ON`: например, `ON migrations.id = sea_lions.sea_lion_id`.

> **Пояснение:** `NATURAL JOIN` опасен. Если завтра в обеих таблицах появится столбец `name` с разным смыслом, соединение пойдёт и по нему, и строки пропадут без всякой ошибки. В рабочих запросах лучше писать `ON` или `USING`.

Общий ответ на вопрос «что взять по умолчанию»: `JOIN`, то есть `INNER JOIN`. А если важно не потерять строки одной из таблиц, берите `LEFT JOIN` и ставьте нужную таблицу слева. Вот как четыре вида соединения выглядят из Python: мы считаем строки и показываем те, в которых есть `NULL`.

```python
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE sea_lions (id INTEGER, name VARCHAR)")
con.execute("CREATE TABLE migrations (id INTEGER, distance INTEGER)")
con.execute("""
    INSERT INTO sea_lions VALUES
        (101, 'Ayah'), (102, 'Spot'), (103, 'Tiger'),
        (104, 'Mabel'), (105, 'Rick'), (106, 'Jolee')
""")
con.execute("""
    INSERT INTO migrations VALUES
        (101, 1000), (102, 1531), (103, 1370), (104, 1622),
        (105, 1491), (201, 2723), (202, 1571)
""")

for kind in ["JOIN", "LEFT JOIN", "RIGHT JOIN", "FULL JOIN"]:
    rows = con.execute(f"""
        SELECT sea_lions.name, migrations.distance
        FROM sea_lions
        {kind} migrations ON migrations.id = sea_lions.id
        ORDER BY sea_lions.name NULLS LAST, migrations.distance
    """).fetchall()
    with_null = [row for row in rows if None in row]
    print(f"{kind:<10} строк: {len(rows)}, с NULL: {with_null}")

natural = con.execute("SELECT * FROM sea_lions NATURAL JOIN migrations")
print("NATURAL JOIN, столбцы:", [col[0] for col in natural.description])
```

```text
JOIN       строк: 5, с NULL: []
LEFT JOIN  строк: 6, с NULL: [('Jolee', None)]
RIGHT JOIN строк: 7, с NULL: [(None, 1571), (None, 2723)]
FULL JOIN  строк: 8, с NULL: [('Jolee', None), (None, 1571), (None, 2723)]
NATURAL JOIN, столбцы: ['id', 'name', 'distance']
```

Наконец, тот самый вопрос про издательство. С `JOIN` его можно решить без вложенности:

```sql
SELECT books.title, publishers.publisher
FROM books
JOIN publishers ON publishers.id = books.publisher_id
WHERE publishers.publisher = 'Northwind Press'
ORDER BY books.title;
```

```text
title        | publisher
Sand Letters | Northwind Press
Stone Garden | Northwind Press
Winter Atlas | Northwind Press
```

> **Пояснение:** подзапрос удобен, когда таблица нужна только для фильтра, а её столбцы в ответе не нужны. `JOIN` удобен, когда столбцы из двух таблиц нужны рядом. Но `JOIN` по связи «один ко многим» размножает строки: сколько оценок у книги, столько раз она и повторится. Перед группировкой всегда сравнивайте число строк до и после соединения.

## Операции над множествами

▶ [1:16:59](https://youtu.be/_2t18Hy9Z0Y?t=4619)

Результат запроса — это множество (`set`) значений. Над двумя такими множествами работают три операции (`set operations`). Допустим, у нас есть множество авторов и множество переводчиков.

- `UNION` берёт тех, кто входит хотя бы в одно множество: автор или переводчик. Совпадения не повторяются.
- `INTERSECT` берёт тех, кто входит в оба: и автор, и переводчик.
- `EXCEPT` вычитает: `authors EXCEPT translators` оставляет тех, кто только автор.

![Таблица: кто попадает в результат UNION, INTERSECT и двух вариантов EXCEPT](/assets/harvard-cs50-sql/lec01-set-operations.png)

Три столбца на диаграмме — три части двух пересекающихся кругов. Строка показывает, какие из них входят в результат операции.

Сначала `UNION`: все, кто автор или переводчик. Ngozi Ade встречается в обоих списках, но в результате она одна:

```sql
SELECT name FROM translators
UNION
SELECT name FROM authors
ORDER BY name;
```

```text
name
Eva Marsh
Fernanda Roa
Han Seo
Laurent Vidal
Margaret Cole
Ngozi Ade
Olga Reiter
Sophie Hale
```

Если нужно, чтобы было видно, кто есть кто, добавьте в каждый запрос столбец с постоянным значением. Тогда Ngozi Ade появится дважды, потому что строки теперь разные:

```sql
SELECT 'author' AS profession, name FROM authors
UNION
SELECT 'translator' AS profession, name FROM translators
ORDER BY name, profession;
```

```text
profession | name
author     | Eva Marsh
author     | Fernanda Roa
author     | Han Seo
author     | Laurent Vidal
translator | Margaret Cole
author     | Ngozi Ade
translator | Ngozi Ade
author     | Olga Reiter
translator | Sophie Hale
```

`INTERSECT` находит тех, кто одновременно автор и переводчик. Ngozi Ade перевела свою книгу на английский сама:

```sql
SELECT name FROM authors
INTERSECT
SELECT name FROM translators;
```

```text
name
Ngozi Ade
```

`EXCEPT` убирает из первого списка тех, кто есть во втором: останутся только авторы, не переводчики.

```sql
SELECT name FROM authors
EXCEPT
SELECT name FROM translators
ORDER BY name;
```

```text
name
Eva Marsh
Fernanda Roa
Han Seo
Laurent Vidal
Olga Reiter
```

Операции подходят и для поиска общего. Например, какие книги вместе перевели Sophie Hale и Margaret Cole? Для каждой берём множество её `book_id` и пересекаем:

```sql
SELECT book_id FROM translated
WHERE translator_id = (SELECT id FROM translators WHERE name = 'Sophie Hale')
INTERSECT
SELECT book_id FROM translated
WHERE translator_id = (SELECT id FROM translators WHERE name = 'Margaret Cole');
```

```text
book_id
3
```

Правила, которые нужно помнить:

- `INTERSECT` и `UNION` можно писать несколько раз подряд и объединять больше двух множеств;
- у всех запросов должно быть одинаковое число столбцов и одинаковые типы: имена авторов с названиями книг объединять нельзя, у них разный смысл;
- чтобы найти тех, кто входит в одно из множеств, но не в оба, лектор оставил домашнее задание: оно среди вопросов в конце страницы.

## Группы

▶ [1:30:29](https://youtu.be/_2t18Hy9Z0Y?t=5429)

Последняя тема лекции — группы (`group`). Они возвращают нас к агрегатным функциям, но уже для связанных таблиц. Допустим, нужна средняя оценка каждой книги. Первая идея — применить `AVG` ко всем оценкам:

```sql
SELECT ROUND(AVG(rating), 2) AS average_rating
FROM ratings;
```

```text
average_rating
3.84
```

Получилось одно число: среднее по всей таблице `ratings`, а не по книгам. Нам нужно сначала разложить оценки по книгам, потом усреднить каждую «пачку». Это делает `GROUP BY`: строки с одним `book_id` собираются в группу, и агрегатная функция считается внутри каждой.

```sql
SELECT book_id, ROUND(AVG(rating), 2) AS average_rating
FROM ratings
GROUP BY book_id
ORDER BY book_id;
```

```text
book_id | average_rating
1       | 4.33
2       | 3.5
3       | 4.5
4       | 2.67
5       | 4.5
6       | 2.5
7       | 4.33
```

Теперь оставим только хорошие книги, со средней выше 4. Условие на среднюю нельзя написать в `WHERE`: `WHERE` фильтрует отдельные строки до группировки, а среднее появляется только после неё. Для условий на группы есть `HAVING`:

```sql
SELECT book_id, ROUND(AVG(rating), 2) AS average_rating
FROM ratings
GROUP BY book_id
HAVING average_rating > 4.0
ORDER BY book_id;
```

```text
book_id | average_rating
1       | 4.33
3       | 4.5
5       | 4.5
7       | 4.33
```

Запрос написан для DuckDB: он допускает псевдоним столбца `average_rating` в `HAVING`. В некоторых базах (например, PostgreSQL) псевдоним там не работает, и нужно повторить выражение `ROUND(AVG(rating), 2)`.

`GROUP BY` умеет не только средние. Заменим `AVG` на `COUNT`, и получим число оценок у каждой книги:

```sql
SELECT book_id, COUNT(rating) AS ratings_count
FROM ratings
GROUP BY book_id
ORDER BY book_id;
```

```text
book_id | ratings_count
1       | 3
2       | 2
3       | 4
4       | 3
5       | 2
6       | 2
7       | 3
```

Наконец, результат можно отсортировать. `ORDER BY` стоит в самом конце, после `HAVING`, потому что сортируют уже готовые группы:

```sql
SELECT book_id, ROUND(AVG(rating), 2) AS average_rating
FROM ratings
GROUP BY book_id
HAVING average_rating > 4.0
ORDER BY average_rating DESC, book_id;
```

```text
book_id | average_rating
3       | 4.5
5       | 4.5
1       | 4.33
7       | 4.33
```

Порядок частей запроса: `SELECT`, `FROM`, `WHERE`, `GROUP BY`, `HAVING`, `ORDER BY`. Чтобы получить название книги вместо `book_id`, нужно соединить результат с таблицей `books`: это `JOIN`, который мы уже знаем. Задание 2 ниже делает именно это.

Итак, мы взяли идеи прошлой недели (`WHERE`, `GROUP BY`, `ORDER BY`) и применили их к базе из многих таблиц, а для связи таблиц научились подзапросам и `JOIN`. В следующий раз вы сами создадите таблицы и опишете связи между ними.

## Итоги лекции

- Реляционная база хранит данные в нескольких таблицах и связывает их, а не складывает всё в одну таблицу с дублями.
- Связь бывает «один к одному», «один ко многим» и «многие ко многим»; вид связи выбирает проектировщик базы.
- Диаграмма «сущность — связь» показывает таблицы и связи; знаки «вороньей лапки» обозначают ноль, один и много.
- Первичный ключ однозначно определяет строку, а внешний ключ хранит значение первичного ключа другой таблицы.
- Для ключа лучше завести свой короткий номер: длинный `ISBN` занимает место, а как число теряет ведущий ноль.
- Связь «многие ко многим» хранится в связующей таблице из двух внешних ключей.
- Подзапрос ставит запрос внутрь другого и выполняется изнутри наружу; `=` годится для одного значения, `IN` для нескольких.
- `JOIN` склеивает строки двух таблиц по совпадению ключей; `LEFT`, `RIGHT` и `FULL` сохраняют несовпавшие строки и заполняют пропуски значением `NULL`.
- `UNION`, `INTERSECT` и `EXCEPT` объединяют, пересекают и вычитают результаты запросов с одинаковыми столбцами.
- `GROUP BY` собирает строки в группы для агрегатных функций, а условия на группы пишут в `HAVING`, не в `WHERE`.

## Ключевые термины

| Термин | English | Значение |
|---|---|---|
| реляционная база данных | `relational database` | База из нескольких связанных таблиц |
| связь | `relationship` | Как строки одной таблицы соответствуют строкам другой |
| «один ко многим» | `one-to-many` | Одной строке соответствует много строк другой таблицы |
| «многие ко многим» | `many-to-many` | С обеих сторон много; нужна связующая таблица |
| диаграмма «сущность — связь» | `ER diagram` | Рисунок: таблицы и связи между ними |
| первичный ключ | `primary key` | Столбец, который однозначно определяет строку |
| внешний ключ | `foreign key` | Столбец со значением первичного ключа другой таблицы |
| связующая таблица | `junction table` | Таблица из двух внешних ключей для связи «многие ко многим» |
| искусственный ключ | `surrogate key` | Номер без смысла в данных, который нужен только как ключ |
| подзапрос | `subquery` | Запрос внутри другого запроса, в скобках |
| соединение таблиц | `JOIN` | Склеивает строки двух таблиц по условию `ON` |
| `NULL` | `NULL` | Значения нет; это не 0 и не пустая строка |
| результат запроса | `result set` | Временная таблица, которую вернул запрос |
| операции над множествами | `set operations` | `UNION`, `INTERSECT`, `EXCEPT` |
| агрегатная функция | `aggregate function` | `COUNT`, `AVG` и другие: одно число на группу строк |
| `HAVING` | `HAVING` | Условие на группы, а не на отдельные строки |

## Что это значит на практике

- Каждая связь «один ко многим» — это внешний ключ на стороне «многих». Найдите его в своей базе, и вы поймёте, как соединять таблицы.
- Считайте строки до и после `JOIN`. Если их стало больше, значит, вы соединились по связи «один ко многим» или «многие ко многим», и суммы по таким данным будут завышены.
- Чтобы найти «сирот», то есть строки без пары, берите `LEFT JOIN` и фильтруйте `WHERE ... IS NULL` по столбцу правой таблицы.
- Не выбирайте естественный ключ вроде `ISBN`, если он длинный или может измениться. Заведите искусственный ключ и храните естественный как обычный столбец.
- Передавайте значения в запрос параметрами (`?` в Python), как мы делаем в практике ниже, а не склеивайте их в строку.
- Перед операциями над множествами проверяйте, что у запросов одинаковое число столбцов и одинаковые типы, а столбцы значат одно и то же.

## Практика

Блоки идут по порядку после блока с данными, в одной сессии `duckdb`. Сначала три задания на SQL, потом два на Python с пакетом `duckdb`. К каждому дан ожидаемый результат: сверьтесь, прежде чем открывать решение.

### Задание 1. Подзапрос и JOIN

Найдите названия книг издательства «Harbor Books» двумя способами: подзапросом и `JOIN`. Ожидается три названия: Heavy Water, Paper Moon, Quiet Party.

<details>
<summary>Решение</summary>

```sql
SELECT title
FROM books
WHERE publisher_id = (
    SELECT id
    FROM publishers
    WHERE publisher = 'Harbor Books'
)
ORDER BY title;
```

```text
title
Heavy Water
Paper Moon
Quiet Party
```

```sql
SELECT books.title
FROM books
JOIN publishers ON publishers.id = books.publisher_id
WHERE publishers.publisher = 'Harbor Books'
ORDER BY books.title;
```

```text
title
Heavy Water
Paper Moon
Quiet Party
```

Оба запроса дают один результат. Подзапрос проще читать, когда столбцы издательства не нужны; `JOIN` позволит вывести и название издательства.

</details>

### Задание 2. Средняя оценка издательства

Для каждого издательства найдите среднюю оценку его книг (округлите до двух знаков) и число оценок. Оставьте издательства, у которых средняя выше 3,5, и отсортируйте по средней по убыванию. Ожидается две строки: Harbor Books (4,5; 6 оценок) и Northwind Press (4,13; 8 оценок).

<details>
<summary>Решение</summary>

```sql
SELECT
    publishers.publisher,
    ROUND(AVG(ratings.rating), 2) AS average_rating,
    COUNT(*) AS ratings_count
FROM publishers
JOIN books ON books.publisher_id = publishers.id
JOIN ratings ON ratings.book_id = books.id
GROUP BY publishers.publisher
HAVING average_rating > 3.5
ORDER BY average_rating DESC;
```

```text
publisher       | average_rating | ratings_count
Harbor Books    | 4.5            | 6
Northwind Press | 4.13           | 8
```

Два `JOIN` проводят нас по цепочке `publishers`, `books`, `ratings`. `GROUP BY` собирает оценки по издательству, `HAVING` отсекает Lantern House: у него средняя 2,6.

</details>

### Задание 3. Книги без оценок

Найдите книги, у которых нет ни одной оценки. Ожидается одна строка: Paper Moon. Подсказка: `LEFT JOIN` оставит книги без пары, и у них оценка будет `NULL`.

<details>
<summary>Решение</summary>

```sql
SELECT books.title
FROM books
LEFT JOIN ratings ON ratings.book_id = books.id
WHERE ratings.rating IS NULL
ORDER BY books.title;
```

```text
title
Paper Moon
```

`LEFT JOIN` сохраняет все книги, а условие `ratings.rating IS NULL` оставляет только те, для которых пара в `ratings` не нашлась.

</details>

### Задание 4. Функция «книги автора»

Напишите на Python функцию `titles_by_author(name)`, которая принимает имя автора и возвращает список его книг по алфавиту. Имя передайте параметром `?`. Ожидается: для Olga Reiter `['Salt Roads', 'Winter Atlas']`, для Fernanda Roa `['Heavy Water', 'Sand Letters']`, для неизвестного имени пустой список.

<details>
<summary>Решение</summary>

```python
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE authors (id INTEGER, name VARCHAR)")
con.execute("CREATE TABLE books (id INTEGER, title VARCHAR)")
con.execute("CREATE TABLE authored (author_id INTEGER, book_id INTEGER)")
con.executemany(
    "INSERT INTO authors VALUES (?, ?)",
    [(10, "Eva Marsh"), (13, "Olga Reiter"), (16, "Fernanda Roa")],
)
con.executemany(
    "INSERT INTO books VALUES (?, ?)",
    [(1, "Stone Garden"), (2, "Winter Atlas"), (3, "Heavy Water"),
     (4, "Salt Roads"), (7, "Sand Letters")],
)
con.executemany(
    "INSERT INTO authored VALUES (?, ?)",
    [(10, 1), (13, 2), (16, 3), (13, 4), (16, 7)],
)


def titles_by_author(name):
    # Имя автора передаём параметром ?, а не склеиваем в строку
    rows = con.execute(
        """
        SELECT title
        FROM books
        WHERE id IN (
            SELECT book_id
            FROM authored
            WHERE author_id IN (SELECT id FROM authors WHERE name = ?)
        )
        ORDER BY title
        """,
        [name],
    ).fetchall()
    return [row[0] for row in rows]


for name in ["Olga Reiter", "Fernanda Roa", "Nobody"]:
    print(name, "->", titles_by_author(name))
```

```text
Olga Reiter -> ['Salt Roads', 'Winter Atlas']
Fernanda Roa -> ['Heavy Water', 'Sand Letters']
Nobody -> []
```

Запрос состоит из трёх вложенных частей, как в лекции. Для неизвестного автора внутренний запрос пуст, и результат пуст.

</details>

### Задание 5. Функция «хорошие книги»

Напишите функцию `good_books(min_avg)`: она возвращает кортежи `(название, средняя оценка, число оценок)` для книг со средней оценкой не ниже `min_avg`, от лучших к худшим. Данные: оценки четырёх книг. Ожидается: для 4,0 две книги (Heavy Water и Stone Garden), для 3,0 три (добавляется Winter Atlas).

<details>
<summary>Решение</summary>

```python
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE books (id INTEGER, title VARCHAR)")
con.execute("CREATE TABLE ratings (book_id INTEGER, rating INTEGER)")
con.executemany(
    "INSERT INTO books VALUES (?, ?)",
    [(1, "Stone Garden"), (2, "Winter Atlas"), (3, "Heavy Water"), (4, "Salt Roads")],
)
con.executemany(
    "INSERT INTO ratings VALUES (?, ?)",
    [(1, 4), (1, 5), (1, 4), (2, 3), (2, 4), (3, 5), (3, 4), (3, 5), (3, 4),
     (4, 3), (4, 3), (4, 2)],
)


def good_books(min_avg):
    # Название, средняя оценка и число оценок. Только книги со средней >= min_avg
    return con.execute(
        """
        SELECT books.title, ROUND(AVG(ratings.rating), 2) AS average_rating,
               COUNT(*) AS ratings_count
        FROM books
        JOIN ratings ON ratings.book_id = books.id
        GROUP BY books.title
        HAVING AVG(ratings.rating) >= ?
        ORDER BY average_rating DESC, books.title
        """,
        [min_avg],
    ).fetchall()


print(good_books(4.0))
print(good_books(3.0))
```

```text
[('Heavy Water', 4.5, 4), ('Stone Garden', 4.33, 3)]
[('Heavy Water', 4.5, 4), ('Stone Garden', 4.33, 3), ('Winter Atlas', 3.5, 2)]
```

Здесь вместе работают `JOIN`, `GROUP BY` и `HAVING`: связь между таблицами, группы и условие на группы.

</details>

## Вопросы для самопроверки

1. Почему нельзя считать, что первая строка таблицы авторов соответствует первой строке таблицы книг?

   <details><summary>Ответ</summary>
   Порядок строк в таблице ничего не значит, и таблицы не знают друг о друге. Добавили строку в одну таблицу и не добавили в другую, и соответствие молча ломается. Связь должна храниться в данных: через ключи.
   </details>

2. Зачем в связующей таблице два внешних ключа? Сколько раз в ней может повториться один `book_id`?

   <details><summary>Ответ</summary>
   Каждая строка связующей таблицы хранит одну пару «автор — книга», поэтому нужны ссылки на обе таблицы. Один `book_id` может повторяться столько раз, сколько у книги авторов: во внешнем ключе повторы допустимы. Уникален только первичный ключ в своей таблице.
   </details>

3. Чем `LEFT JOIN` отличается от обычного `JOIN`? Что будет в столбцах строки Jolee в каждом случае?

   <details><summary>Ответ</summary>
   Обычный `JOIN` оставляет только строки с парой, и Jolee пропадает. `LEFT JOIN` сохраняет все строки левой таблицы, и у Jolee расстояние и число дней равны `NULL`.
   </details>

4. Когда нужен `IN`, а когда достаточно `=`? Что произойдёт в DuckDB, если поставить `=`, а подзапрос вернёт две строки?

   <details><summary>Ответ</summary>
   `=` годится, если подзапрос возвращает ровно одно значение; `IN` нужен для набора значений. DuckDB остановит запрос с ошибкой о нескольких строках, а SQLite молча возьмёт первую.
   </details>

5. Почему условие «средняя оценка выше 4» пишут в `HAVING`, а не в `WHERE`?

   <details><summary>Ответ</summary>
   `WHERE` фильтрует отдельные строки до группировки, а средняя оценка существует только после `GROUP BY`. Условия на группы пишут в `HAVING`.
   </details>

6. Как получить тех, кто входит в одно из двух множеств, но не в оба (домашнее задание лектора)?

   <details><summary>Ответ</summary>
   Нужно вычесть пересечение из объединения: взять `A EXCEPT B`, потом `B EXCEPT A` и объединить результаты через `UNION`. Для авторов и переводчиков получится всё, кроме Ngozi Ade.

   ```sql
(SELECT name FROM authors EXCEPT SELECT name FROM translators)
UNION
(SELECT name FROM translators EXCEPT SELECT name FROM authors)
ORDER BY name;
```

```text
name
Eva Marsh
Fernanda Roa
Han Seo
Laurent Vidal
Margaret Cole
Olga Reiter
Sophie Hale
```

   </details>

Предыдущая: [Запросы: SELECT, WHERE, ORDER BY](/lecture-summaries/data/harvard-cs50-sql/00-querying/). Следующая: [Проектирование схемы: нормализация, типы, ограничения](/lecture-summaries/data/harvard-cs50-sql/02-designing/).
