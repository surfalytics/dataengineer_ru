# Figures

| Глава | Figure | Идея | Наш файл | Статус |
|---|---|---|---|---|
| Обзор | (нет) | Карта книги: 12 глав в трёх частях | ch00-book-map.png | redrawn (наша схема, обзор) |
| 1 | (нет) | Цепочка причин: от хранилища к data debt и data contract | ch01-causes-chain.png | redrawn (наша схема, главная) |
| 1 | (текст, раздел про data debt) | Микросервисы против плотной связи данных | ch01-coupling.png | redrawn (наша схема) |
| 1 | (текст, раздел про GIGO) | Спираль data debt | ch01-debt-spiral.png | redrawn (наша схема) |
| 1 | Figure 1-3 | Мало/много данных и шум | ch01-data-centric.png | redrawn (с цифрами нашего ch01_noise.py) |
| 1 | Figure 1-1 | Пример ERD | — | skipped: пример диаграммы без новой идеи, ERD объяснён в тексте |
| 1 | Figure 1-2 | Google Trends «digital transformation» | — | skipped: график интереса, идея есть в тексте |
| 1 | Figure 1-4 | Принцип Парето при настройке модели | — | skipped: один тезис, хватает одного предложения в тексте |
| 2 | (текст, раздел «Измерение качества») | Ведущие и отстающие показатели качества данных | ch02-indicators.png | redrawn (наша схема, главная) |
| 2 | Figure 2-2 | Поток данных OLTP и OLAP, роли по сторонам | ch02-oltp-olap.png | redrawn |
| 2 | Figure 2-3, 2-4 | Пример Kelp: отзывы в 3NF и три способа посчитать среднюю оценку | ch02-kelp-stars.png | redrawn (наши числа из ch02_quality_metrics.sql) |
| 2 | (текст, раздел «Кого это задевает») | Одно изменение у producer и боль четырёх ролей | ch02-personas.png | redrawn (наша схема) |
| 2 | Figure 2-1 | Временная шкала отрасли данных | — | skipped: декоративная шкала, идея в одном абзаце текста |
| 3 | (текст, раздел про разницу в разработке) | Два рабочих процесса: ПО и данные | ch03-two-workflows.png | redrawn (наша схема, главная) |
| 3 | Figure 3-2 | Связи между командами: ревью внутри команды работает, между командами нет | ch03-no-pr-for-data.png | redrawn |
| 3 | Figure 3-5 | Четыре формы concept drift | ch03-drift-types.png | redrawn (с примерами из текста) |
| 3 | Figure 3-6 | Связи растут быстрее числа людей | ch03-connections.png | redrawn (числа из ch03_connections.py) |
| 3 | Figure 3-7 | Охват проблемы без контракта и с контрактом | ch03-contract-scope.png | redrawn |
| 3 | Figure 3-1 | Интерфейс pull request на GitHub | — | skipped: скриншот |
| 3 | Figure 3-3 | Круг участников на разных поверхностях жизненного цикла данных | — | skipped: идея (нужны все затронутые люди) есть в тексте |
| 3 | Figure 3-4 | Аналогия: период полураспада элементов и скорость устаревания данных | — | skipped: аналогия, хватает двух предложений |
| 4 | Figure 4-4 | Workflow `data contract` из 7 шагов | ch04-workflow.png | redrawn (главная) |
| 4 | Figure 4-6 | Где внедрять контракт: этапы A-G | ch04-lifecycle.png | redrawn |
| 4 | (текст) | Кривая зрелости: awareness, collaboration, ownership | ch04-maturity.png | redrawn (наша схема) |
| 4 | Figure 4-8 | Фонарик (observability) и лазерная указка (контракты) | ch04-contracts-vs-observability.png | redrawn |
| 4 | Figure 4-1 | Merge conflict в системе контроля версий | — | skipped: скриншот, идея в тексте |
| 4 | Figure 4-2 | Данные текут между командами, `software engineer` работают внутри команд | — | skipped: идея описана в тексте одним предложением |
| 4 | Figure 4-3 | Видимость использования данных скрыта | — | skipped: один тезис, хватает текста |
| 4 | Figure 4-5 | Маховик использования данных | — | skipped: декоративный, идея в тексте шага 2 |
| 4 | Figure 4-7 | Интерфейсы software product и data product | — | skipped: идея передана определением в тексте |
| 5 | Figure 5-1 | Четыре компонента архитектуры data contract | ch05-components.png | redrawn (главная) |
| 5 | Figure 5-2 | Места для контрактов (точки A-D), итерация схемы из главы 4 | — | skipped: повторяет схему главы 4, места описаны в тексте |
| 5 | Figure 5-3 | Batch prediction в ML с контрактом между OLAP и OLTP | — | skipped: идея в одном абзаце текста, схема ничего не добавляет |
| 5 | Figure 5-4 | Event sourcing через publish-subscribe | ch05-event-patterns.png | redrawn (вместе с 5-5) |
| 5 | Figure 5-5 | Event streaming с окнами | ch05-event-patterns.png | redrawn (вместе с 5-4) |
| 5 | Figure 5-6 | Поток контракта: свои данные на чужой платформе | ch05-third-party-gate.png | redrawn |
| 5 | Figure 5-7 | Жизненный цикл бизнес-логики | ch05-business-logic.png | redrawn |
| 5 | Figure 5-8 | Проверка схемы в CI/CD | ch05-schema-gate.png | redrawn (вместе с 5-9) |
| 5 | Figure 5-9 | Поток потребления метаданных: registry и каталог | ch05-schema-gate.png | redrawn (вместе с 5-8, как источник истины) |
| 6 | (нет) | Карта главы: три метода detection, нарушение, три механизма prevention | ch06-overview.png | redrawn (наша схема, главная) |
| 6 | Figure 6-2 | Шаблон write-audit-publish и dead letter queue | ch06-wap.png | redrawn |
| 6 | Figure 6-3, 6-4 | Source code flow graph + data lineage = end-to-end lineage | ch06-end-to-end.png | redrawn (6-4 объяснён текстом) |
| 6 | Figure 6-5 | Статический анализ в pull request: first_name, last_name -> full_name | ch06-sca-flow.png | redrawn |
| 6 | Figure 6-8 | Процесс мониторинга нарушений и оповещений | ch06-alert-workflow.png | redrawn |
| 6 | Figure 6-1 | Подмножество business logic lifecycle из главы 5 | — | skipped: схема главы 5, идея в тексте |
| 6 | Figure 6-6 | Static code analysis в Glassdoor | — | skipped: разбирается в главе 8 |
| 6 | Figure 6-7 | CI/CD «восьмёрка» и место data contracts | — | skipped: идея в тексте и на схеме ch06-alert-workflow |
| 7 | Figure 7-1 | Схема базы Met museum (таблицы с ключом object_id) | — | skipped: схема таблиц без новых идей, суть в тексте |
| 7 | Figure 7-2 | Архитектура приложения музея: Postgres, API, CRUD | — | skipped: описана в одном абзаце |
| 7 | Figure 7-3 | Workflow data contract: четыре компонента | ch07-four-components.png | redrawn |
| 7 | Figure 7-4 | Data assets: docker compose и миграция | ch07-ci-flow.png | redrawn (объединён с 7-6, 7-8) |
| 7 | Figure 7-5 | Detection: каталог, контракты, сравнение | ch07-detection.png | redrawn |
| 7 | Figure 7-6 | Prevention: unit test в CI/CD | ch07-ci-flow.png | redrawn (объединён с 7-4, 7-8) |
| 7 | Figure 7-7 | Комментарий о нарушении в pull request | — | skipped: скриншот GitHub |
| 7 | Figure 7-8 | Граф workflow из 13 шагов | ch07-ci-flow.png | redrawn (сжат до 8 блоков) |
| 7 | Figure 7-9 | CI/CD падает | — | skipped: скриншот |
| 7 | Figure 7-10 | CI/CD снова зелёный | — | skipped: скриншот |
| 7 | Figure 7-11 | CI/CD зелёный после новой таблицы | — | skipped: скриншот |
| 7 | (наша) | Сценарий нарушения от запроса до merge | ch07-scenario.png | redrawn (наша схема) |
| 8 | (нет) | Три истории рядом: боль, причина, решение, общий вывод | ch08-three-stories.png | redrawn (наша схема, главная) |
| 8 | Figure 8-1 | Convoy: контракты в CI/CD, версии отдельно от операционных БД | ch08-convoy-contract.png | redrawn (по тексту: в оригинале схема из статьи авторов) |
| 8 | Figure 8-2 | Glassdoor: путь brand impressions и четыре компонента | ch08-glassdoor-flow.png | redrawn (по тексту, детали схемы оригинала не пересказаны) |
| 8 | Figure 8-3 | Adevinta Spain: definition time, пять шагов | ch08-adevinta-definition.png | redrawn |
| 8 | Figure 8-4 | Adevinta Spain: runtime ingestion, пять шагов | ch08-adevinta-runtime.png | redrawn |
| 9 | Table 9-1 | Как отличается работа команд разработки и данных | ch09-perception-gap.png | redrawn (таблица пересобрана, схема с тремя примерами Convoy) |
| 9 | (текст) | Пять шагов закрытия разрыва | ch09-adoption-steps.png | redrawn (наша схема) |
| 9 | (текст) | Правило 1-10-100 и `data contract` | ch09-cost-1-10-100.png | redrawn (наша схема) |
| 9 | (текст) | Параллель DevSecOps и shift left data | ch09-devsecops-parallel.png | redrawn (наша схема) |
| 9 | Figure 9-1 | Жизненный цикл бизнес-логики | — | skipped: повтор рисунка из главы 6, ссылка на главу 6 |
| 10 | Figure 10-1 | Цепочка поставок товара и цепочка поставок данных | ch10-supply-chain.png | redrawn (главная схема) |
| 10 | (текст, раздел про airplane и airline) | Airplane project и airline project | ch10-airplane-airline.png | redrawn (наша схема) |
| 10 | Figure 10-2 | Дерево проблем (issue tree) для change management | ch10-issue-tree.png | redrawn |
| 10 | Figure 10-3 | Матрица приоритетов (влияние и простота) | — | skipped: в тексте только оси, схема без новых идей |
| 10 | Figure 10-4 | Принцип пирамиды: рекомендация, три аргумента, шесть фактов | ch10-pyramid.png | redrawn |
| 11 | (нет) | Три фазы главы: выбор, бизнес-кейс, масштабирование | ch11-path.png | redrawn (наша схема, главная) |
| 11 | Figure 11-2 | Value stream карта logistics cost ledger | ch11-value-stream.png | redrawn (упрощённо) |
| 11 | Figure 11-3, 11-4 | Матрицы влияние×интерес и вероятность×влияние | ch11-matrices.png | redrawn (две матрицы на одной схеме) |
| 11 | (текст) | Восемь шагов Коттера | ch11-kotter.png | redrawn (наша схема) |
| 11 | Figure 11-1 | Фото Манхэттенского моста | — | skipped: фотография, идея steel thread объяснена в тексте |
| 12 | Figure 12-1 | Три группы метрик (технические, команды, бизнес) и их пересечения | ch12-three-categories.png | redrawn (главная схема) |
| 12 | Figure 12-3 | MVMT: логистика, от North Star до отчёта logistics cost ledger | ch12-metric-tree.png | redrawn |
| 12 | Table 12-1 и разделы про фазы | Цели, метрики и сигналы успеха трёх фаз | ch12-phases-metrics.png | redrawn (наша схема) |
| 12 | (текст, раздел про storytelling) | Три акта monomyth, вопросы и примеры | ch12-monomyth.png | redrawn (наша схема) |
| 12 | Figure 12-2 | Общий вид MVMT без примера | — | skipped: общую идею показывает Figure 12-3 |
| 12 | Table 12-2 | Три примера историй (departure, transformation, return) | — | skipped: пересказана текстом и таблицей на странице |
