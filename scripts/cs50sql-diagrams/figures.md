# Figures

| Лекция | Что на слайде | Идея | Наш файл | Статус |
|---|---|---|---|---|
| 0 | Древняя таблица, список книг и авторов | Строка — один объект, столбец — один признак | lec00-table-anatomy.png | own |
| 0 | Ключевые слова по порядку: SELECT, WHERE, ORDER BY, LIMIT | Шаги запроса | lec00-query-flow.png | own |
| 0 | LIKE, `%`, `_` | Шаблоны и совпадения | lec00-like-patterns.png | own |
| 0 | COUNT, DISTINCT | COUNT(*) и COUNT(столбец) | lec00-count-null.png | own |
| 0 | Логотипы DBMS, VS Code | Декорации | — | skipped: нет идеи для схемы |
| 1 | ER diagram базы книг, crow's foot | Сущности и связи | lec01-er-diagram.png | redrawn (наши таблицы) |
| 1 | Таблицы authors, authored, books, три вложенных запроса | Путь через связующую таблицу | lec01-subquery-chain.png | redrawn |
| 1 | Таблицы sea lions и migrations, четыре JOIN | Какие строки остаются | lec01-join-kinds.png | redrawn как таблица |
| 1 | Круги авторов и переводчиков | UNION, INTERSECT, EXCEPT | lec01-set-operations.png | redrawn как таблица |
| 1 | Таблицы с ISBN, ratings и books | Первичный и внешний ключ | — | skipped: показано таблицами в тексте |
| 2 | Шаги лекции: Normalizing, CREATE TABLE, Data Types, Constraints, ALTER TABLE | Карта проектирования схемы | lec02-map.png | own |
| 2 | Таблица поездок и её разбиение на riders, stations; ER-диаграмма | Нормализация и связь «многие ко многим» | lec02-normalize.png | redrawn |
| 2 | Type affinities: 10 и 25 в столбцах TEXT и INTEGER | Родство типов SQLite против строгого типа DuckDB | lec02-types.png | own |
| 2 | Схема swipes с PRIMARY KEY, FOREIGN KEY, CHECK, DEFAULT, NOT NULL | Где какое ограничение | lec02-constraints.png | own |
| 2 | Фотографии метро Бостона, CharlieCard | Декорации | — | skipped: нет идеи для схемы |
| 2 | Размеры целых (0-8 байт) | Деталь SQLite, объяснена одной фразой | — | skipped: в тексте одна фраза |
| 3 | Create, Read, Update, Delete, таблица collections с вставляемыми строками | Три команды записи, защита и триггер | lec03-write-map.png | own |
| 3 | Слайды про .import, CSV без id и INSERT ... SELECT | Импорт через промежуточную таблицу | lec03-csv-staging.png | redrawn |
| 3 | Слайды artists, created, collections: удаление и ON DELETE CASCADE | Два шага против каскада | lec03-fk-delete.png | redrawn |
| 3 | Слайды DELETE: таблица с удаляемыми строками | Не рисовали: описано текстом и таблицей результата | — | skipped: показано запросом и выводом |
| 4 | Три таблицы (authors, authored, books) сжимаются в одну (name, title); подпись «View: a virtual table defined by a query»; список Simplifying, Aggregating, Partitioning, Securing | Представление — сохранённый запрос; четыре применения | lec04-view-idea.png | own (по слайдам) |
| 4 | Слайд про `CREATE VIEW`, `CREATE TEMPORARY VIEW`, `CTE` | Три срока жизни: схема, соединение, один запрос | lec04-lifetimes.png | own |
| 4 | Слайды Soft Deletions: collections и current_collections, синтаксис `INSTEAD OF DELETE` | Удаление по представлению превращается в UPDATE таблицы | lec04-soft-delete.png | own |
| 4 | Слайды Aggregating: оценки book_id 1 и 2 сжимаются в 3.67 и 2.5 | Агрегат сжимает строки в одно число | — | skipped: числа даны в тексте |
| 4 | Слайды Partitioning (таблица books по годам) и Securing (rides с rider и без) | Срез по условию; скрытый столбец | — | skipped: таблицы воспроизведены в SQL-блоках с настоящим выводом |
| 5 | Слайды про полный просмотр, индекс, covering index, partial index, vacuum, транзакции, блокировки | Карта лекции: три задачи оптимизации | lec05-map.png | own |
| 5 | Дерево из корня Frozen / Soul и листьев с названиями фильмов | B-tree: корень указывает на лист, лист ссылается на строку | lec05-btree.png | redrawn |
| 5 | EXPLAIN QUERY PLAN для запроса про Tom Hanks до и после индексов | Три чтения таблиц: просмотр и поиск по индексу | lec05-hanks-plan.png | own |
| 5 | Таблица логов двух переводов Charlie и снятия Alice, затем та же таблица по очереди | Состояние гонки и изоляция | lec05-race.png | redrawn |
| 5 | Слайды ER-диаграммы IMDb и таблицы stars | Данные лекции | — | skipped: описано в тексте |
| 5 | Слайды Locks: unlocked, shared, exclusive | Три состояния блокировки | — | skipped: таблица в тексте |
| 6 | Нет рисунка (схема из разговора) | Пути роста базы | lec06-map.png | own |
| 6 | Диаграмма запроса и ответа во времени | Синхронная и асинхронная репликация | lec06-replication.png | redrawn |
| 6 | Деление имён и ключей между серверами | Sharding, hotspot, точка отказа | lec06-sharding.png | redrawn |
| 6 | Слайды про SQL injection и prepared statement | Ввод склеен с запросом и подготовленный запрос | lec06-injection.png | own |
| 6 | Таблицы типов MySQL и PostgreSQL | Таблицы на странице | — | skipped: пересобраны таблицами |
| курс | — | Карта курса: семь лекций в четырёх блоках | course-map.png | own |
