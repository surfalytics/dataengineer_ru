# Figures

| Глава | Figure | Идея | Наш файл | Статус |
|---|---|---|---|---|
| 1 | Figure 1.1 | Эволюция платформ данных: хранилище, хранилище + lake, облако, `lakehouse` | ch01-evolution.png | redrawn (с главной проблемой каждого поколения) |
| 1 | — (наша схема) | Строчное и колоночное хранение для аналитики | ch01-row-vs-column.png | own (идея из раздела 1.2) |
| 1 | — (наша схема) | Hive и Iceberg: где происходит отсечение | ch01-hive-vs-iceberg.png | own (идея из раздела 1.5) |
| 1 | — (наша схема) | Копии данных против одной копии для многих движков | ch01-one-copy.png | own (идея из раздела 1.6) |
| 2 | 2.1 | Формат таблиц как обёртка: каталог, метаданные, файлы данных | ch02-metadata-layers.png | redrawn (объединён с 2.3) |
| 2 | 2.2 | Таблица lakehouse: метаданные и файлы данных | — | skipped: покрыт 2.3 и текстом |
| 2 | 2.3 | Слои метаданных, чтение и запись | ch02-metadata-layers.png | redrawn |
| 2 | 2.4 | Отсечение файлов по статистике | ch02-pruning.png | redrawn |
| 2 | 2.5 | Time travel и snapshot | ch02-time-travel.png | redrawn |
| 2 | 2.6 | Пять слоёв lakehouse | ch02-five-layers.png | redrawn |
| 3 | 3.1 | Путь данных: Postgres, Spark, Iceberg, Dremio, Superset | ch03-stack.png | redrawn |
| 3 | 3.2 | Стек по слоям lakehouse | ch03-stack.png | redrawn (в одной схеме с 3.1) |
| 3 | 3.3 | Вывод docker --version | — | skipped: скриншот |
| 3 | 3.4 | Сеть контейнеров Docker | — | skipped: описано в тексте и таблице |
| 3 | 3.5-3.7 | Скриншоты Docker, Jupyter | — | skipped: скриншоты |
| 3 | 3.8 | Файлы таблицы в MinIO | ch03-write-result.png | redrawn |
| 3 | 3.9-3.18 | Скриншоты Dremio и Superset | — | skipped: скриншоты интерфейса |
| 3 | — | Отсечение по статистике (пример из текста) | — | skipped: та же идея, что ch02-pruning; ссылка на главу 2 |
| 3 | 3.13 | История snapshot (time travel) | — | skipped: та же идея, что ch02-time-travel; ссылка на главу 2 |
| 4 | Figure 4.1 | Путь от аудита к внедрению: пять шагов | ch04-audit-path.png | redrawn |
| 4 | Figure 4.2 | Группы заинтересованных сторон | ch04-stakeholders.png | redrawn (вместе с 4.3) |
| 4 | Figure 4.3 | Вопросы к сторонам | ch04-stakeholders.png | redrawn (вместе с 4.2) |
| 4 | Figure 4.4 | Аудит как карта: сценарии и требования | ch04-requirements-map.png | redrawn |
| 4 | Figure 4.5 | Требования Hamerliva Bank по пяти компонентам | ch04-requirements-map.png | redrawn (вместе с 4.4) |
| 4 | Figure 4.6 | Архитектура Hamerliva Bank | ch04-hamerliva-architecture.png | redrawn |
| 5 | 5.1-5.4 | Факторы производительности, безопасности, целостности и стоимости | ch05-requirements-map.png (одна схема на четыре рисунка) | redrawn |
| 5 | 5.5, 5.6 | Блок против объекта | ch05-block-vs-object.png | redrawn |
| 5 | 5.8, 5.9 | Row group и статистика, пропуск по id | ch05-parquet-pruning.png | redrawn (5.9 — текст) |
| 5 | 5.7, 5.10 | Движки, S3 API, Parquet и метаданные в хранилище | ch05-s3-api-stack.png | redrawn |
| 5 | Table 5.1 | Сводка вендоров | таблица на странице | rebuilt as table |
| 6 | 6.1 | Пропускная способность: сколько записей за окно | — | skipped: простая иллюстрация, хватает текста |
| 6 | 6.2 | Задержка: система 1 даёт данные за 5 секунд, система 2 за 30 | — | skipped: хватает текста |
| 6 | 6.3 | Checkpoint и повтор после сбоя | — | skipped: идея в тексте |
| 6 | 6.4, 6.5, 6.6 | batch, micro-batch, streaming | ch06-ingestion-models.png | redrawn (в одной схеме) |
| 6 | 6.7, 6.8, 6.9, 6.10 | append, overwrite, файлы удалений, merge | ch06-write-ops.png | redrawn (в одной схеме) |
| 6 | — | Протокол фиксации, optimistic concurrency | — | skipped: та же идея, что ch07-optimistic-commit; ссылка на главу 7 |
| 6 | — | Требование и выбор инструмента | ch06-tool-choice.png | own |
| 7 | 7.1, 7.2, 7.4, 7.5 | Каталог между движком и хранилищем: имя таблицы → файл метаданных → манифесты → файлы данных | ch07-catalog-role.png | redrawn (объединены 4 рисунка; добавлены 4 задачи каталога) |
| 7 | 7.3 | Оптимистическая фиксация: проверка номера версии до и после записи | ch07-optimistic-commit.png | redrawn (два писателя, сценарий наш) |
| 7 | 7.6 | Права на уровне пространства имён и таблицы | — | skipped: идея в тексте (два уровня проверки), картинка ничего не добавляет |
| 7 | 7.7, 7.8, 7.9 | Клиенты на каждом языке для каждого каталога против одной REST-спецификации | ch07-rest-spec.png | redrawn (до и после на одной схеме; объединены 3 рисунка) |
| 7 | 7.10 | Hadoop catalog и `version-hint.text` | — | skipped: идея в тексте раздела Hadoop catalog; лимит 4 схемы |
| 7 | Table 7.1 | Сравнение каталогов | ch07-catalog-kinds.png | redrawn как три группы; полная таблица на странице |
| 8 | 8.1, 8.2, 8.3 | Источники, слой federation (движок, semantic layer, интерфейсы), BI и AI | ch08-federation-overview.png | redrawn (три рисунка объединены) |
| 8 | 8.4, 8.5 | Интерфейсы JDBC/ODBC, REST, Arrow Flight/ADBC, MCP и клиенты | ch08-interfaces.png | redrawn |
| 8 | 8.7, 8.10 | Архитектуры Dremio и Trino | ch08-dremio-trino-architecture.png | redrawn |
| 8 | 8.8 | Подмена запроса на aggregation reflection | ch08-reflection.png | redrawn |
| 8 | 8.6, 8.9 | Платформы Dremio и Trino: источники и интерфейсы | — | skipped: повторяет 8.2 и 8.4, источники в таблицах на странице |
| 9 | own | Карта главы: от таблиц Iceberg через открытые интерфейсы к BI, ноутбукам и AI-агентам | ch09-consumption-map.png | redrawn |
| 9 | Figure 9.1 | Отделы копируют данные в свои хранилища; в lakehouse одна копия и общий semantic layer | ch09-silos-vs-lakehouse.png | redrawn |
| 9 | Figure 9.2 | JDBC/ODBC-драйверы для Dremio и Trino | — | skipped: идея уже в карте главы (JDBC / ODBC между движком и BI) |
| 9 | Figure 9.3 | JDBC передаёт строки, Arrow Flight передаёт колонки | ch09-jdbc-vs-flight.png | redrawn |
| 9 | Figure 9.4 | Вопрос на естественном языке проходит через LLM и MCP-сервер к semantic layer и движку запросов | ch09-mcp-flow.png | redrawn |
| 10 | 10.1 | Мелкие файлы: больше операций ввода-вывода на те же строки | ch10-problems-map.png | redrawn: в общей карте проблем |
| 10 | 10.2, 10.3 | Плохая и хорошая colocation на примере цветов | ch10-problems-map.png | redrawn: в общей карте проблем, пример в тексте |
| 10 | 10.4, 10.5 | Разрастание метаданных и идеальная раскладка | ch10-problems-map.png | redrawn: в общей карте проблем |
| 10 | 10.6 | COW и MOR при удалении строк | — | skipped: COW и MOR уже нарисованы в главе 2, здесь текст |
| 10 | 10.7 | До и после compaction | ch10-compaction.png | redrawn |
| 10 | 10.8, 10.9 | Snapshot изоляция и удаление устаревших snapshot | ch10-expiration.png | redrawn |
| 10 | — | Цепочка удаления персональных данных (наша схема) | — | skipped: та же идея, что ch11-secure-delete; ссылка на главу 11 |
| 11 | 11.1 | DAG: порядок задач без циклов | — | skipped: общий пример, объяснён текстом и показан в ch11-metadata-trigger |
| 11 | 11.2 | Условный запуск compaction по метаданным | ch11-metadata-trigger.png | redrawn (с политикой, expire и метриками) |
| 11 | 11.3 | Удаление записи: snapshot и файлы | ch11-secure-delete.png | redrawn (четыре шага) |
| 11 | 11.4 | Версионирование объектов | ch11-dr-layers.png | merged: защита слоёв в одной схеме |
| 11 | 11.5 | Метрики snapshot и точка восстановления | ch11-rollback.png | redrawn вместе с rollback |
| 11 | 11.6 | Резервные копии каталога, метаданных и данных | ch11-dr-layers.png | redrawn |
