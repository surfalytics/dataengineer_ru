# Код конспекта

## Статус примеров

| Лекция | Пример | Файл | Статус |
|---|---|---|---|
| 0 | Таблица longlist (20 выдуманных книг) и функция connect() | lec00_books.py | ok |
| 0 | Запросы из Python: fetchall, параметр ?, ошибка в имени столбца | lec00_first_query.py | ok |
| 0 | Задание 4: функция top_books | lec00_task4.py | ok |
| 0 | Задание 5: отчёт о NULL по всем столбцам | lec00_task5.py | ok |
| 0 | SQL-блоки страницы (setup, запросы, задания 1-3) | на странице, проверка check_sql.py | ok |
| 1 | Ограничения первичного и внешнего ключа | lec01_keys.py | ok |
| 1 | `=` и `IN` в подзапросе | lec01_subquery_in.py | ok |
| 1 | Виды `JOIN` и `NATURAL JOIN` | lec01_join_kinds.py | ok |
| 1 | Задание 4: книги автора с параметром | lec01_task4.py | ok |
| 1 | Задание 5: хорошие книги, `JOIN` и `HAVING` | lec01_task5.py | ok |
| 1 | SQL-блоки страницы (задания 1-3) | на странице, проверка `check_sql.py` | ok |
| 2 | Нормализация плоской таблицы поездок в riders, stations, visits | lec02_normalize.py | ok |
| 2 | CREATE TABLE без типов (ошибка), с типами, схема из служебных таблиц, схема из строки | lec02_create.py | ok |
| 2 | Деньги: float, DECIMAL, центы; строгие типы DuckDB | lec02_types.py | ok |
| 2 | Ограничения: PRIMARY KEY, UNIQUE, NOT NULL, FOREIGN KEY, составной ключ, rowid | lec02_constraints.py | ok |
| 2 | ALTER TABLE, пределы внешних ключей, итоговая схема cards, stations, swipes | lec02_alter.py | ok |
| 2 | Задание 3: четыре неверные вставки | lec02_task3.py | ok |
| 2 | Задание 4: функция show_schema | lec02_task4.py | ok |
| 2 | SQL-блоки страницы (схемы, ALTER, задания 1-2) | на странице, проверка check_sql.py | ok |
| 3 | Ограничения UNIQUE, NOT NULL, свой id против последовательности, откат многострочного INSERT | lec03_errors.py | ok |
| 3 | Внешний ключ: отказ при удалении, ON DELETE CASCADE не поддержан | lec03_fk.py | ok |
| 3 | Задача 3: журнал продаж вместо триггера, транзакция | lec03_task3.py | ok |
| 3 | Задача 4: импорт CSV без id через COPY со списком столбцов | lec03_task4.py | ok |
| 3 | Блоки sql страницы (один сеанс DuckDB, по порядку) | в самой странице | ok |
| 3 | Триггеры SQLite, `.import`, `ON DELETE CASCADE` | в странице | не запускается: нет в DuckDB |
| 4 | Срок жизни представления, временного представления и CTE | lec04_lifetime.py | ok |
| 4 | Представление нельзя менять: ошибки UPDATE, DELETE, INSERT | lec04_readonly.py | ok |
| 4 | Задание 3: представление на каждый год | lec04_task3.py | ok |
| 4 | Задание 4: мягкое удаление и возврат через ON CONFLICT | lec04_task4.py | ok |
| 4 | SQL-блоки страницы (одна сессия DuckDB) | на странице | ok |
| 4 | Триггеры INSTEAD OF (SQLite), GRANT/REVOKE (PostgreSQL) | на странице | не запускается: в DuckDB нет триггеров и пользователей |
| 5 | План запроса до и после индексов (EXPLAIN ANALYZE) | lec05_plan.py | ok |
| 5 | B-tree из девяти названий и счёт шагов | lec05_btree.py | ok |
| 5 | Partial index: ошибка DuckDB и доля строк | lec05_partial.py | ok |
| 5 | Размер файла после DROP INDEX, VACUUM и CHECKPOINT | lec05_vacuum.py | ok |
| 5 | Перевод в транзакции и откат | lec05_transfer.py | ok |
| 5 | Состояние гонки без транзакций и в транзакциях | lec05_race.py | ok |
| 5 | Блокировка файла между процессами | lec05_lock.py | ok |
| 5 | Задание 3: функция transfer | lec05_task3.py | ok |
| 5 | SQL-блоки страницы (одна сессия DuckDB) | на странице | ok |
| 5 | Covering index, partial index (SQLite) | на странице | не запускается: в DuckDB нет INCLUDE и partial index |
| 6 | Размеры целых типов и переполнение | lec06_ints.py | ok |
| 6 | DOUBLE и DECIMAL | lec06_decimal.py | ok |
| 6 | ENUM и VARCHAR(n) в DuckDB | lec06_enum.py | ok |
| 6 | Процедура sell в транзакции | lec06_sell.py | ok |
| 6 | Синхронная и асинхронная репликация (модель) | lec06_replication.py | ok |
| 6 | Sharding и hotspot (модель) | lec06_sharding.py | ok |
| 6 | SQL injection и параметры | lec06_injection.py | ok |
| 6 | Задание 3: безопасный вход | lec06_task3.py | ok |
| 6 | MySQL и PostgreSQL: сервер, процедуры, GRANT, PREPARE | блоки в странице | не запускается: нужен сервер MySQL или PostgreSQL |
| 6 | SQL-блоки DuckDB (схема метро, макросы, view, PREPARE, задания 1-2) | блоки в странице | ok (проверены в DuckDB CLI) |
