---
title: "Architecting an Apache Iceberg Lakehouse — конспект книги"
head:
  - tag: title
    content: "Lakehouse на Apache Iceberg: конспект книги | Инжиниринг Данных"
description: "Конспект книги Алекса Мерседа на русском: как спроектировать lakehouse на Apache Iceberg — хранение, ingestion, каталог, federation, потребление и обслуживание."
author: "Alex Merced"
about: "Как спроектировать `lakehouse` на Iceberg: аудит и требования, хранение, `ingestion`, каталог, `federation`, потребление, обслуживание и эксплуатация. 11 глав"
sidebar:
  order: 0
  label: "Обзор книги"
tags:
  - books
  - iceberg
  - lakehouse
---

**Architecting an Apache Iceberg Lakehouse: A scalable, open source data platform** — книга Alex Merced, Manning, 2026 год. Предисловие написал Tim Berglund, послесловие — Adi Polak. Автор объясняет, как спроектировать `lakehouse` на Apache Iceberg: от аудита текущей платформы до выбора инструментов для каждого слоя и ежедневной эксплуатации. В книге 11 глав, они собраны в три части.

> Это подробный пересказ на русском, а не перевод. За полным текстом идите в оригинал.

📥 [Скачать конспект в EPUB](/downloads/architecting-an-apache-iceberg-lakehouse.epub) — для телефона и электронной книги.

![Пять слоёв lakehouse на Iceberg: хранение, ingestion, каталог, federation и потребление](/assets/architecting-an-apache-iceberg-lakehouse/ch02-five-layers.png)

Эта схема из главы 2 — и есть карта книги: главы 5–9 разбирают по одному слою, снизу вверх.

## О чём книга простыми словами

Хранилища данных быстры, но дороги, и данные в них лежат в закрытом формате. `Data lake` дёшев, но без транзакций и схем он быстро превращается в свалку файлов. `Lakehouse` соединяет дешёвое хранение `data lake` с надёжностью хранилища. Apache Iceberg — открытый формат таблиц, который добавляет над файлами Parquet слой метаданных, и набор файлов начинает вести себя как настоящая таблица.

Эта книга не про внутреннее устройство Iceberg, а про архитектуру вокруг него. Автор делит `lakehouse` на пять слоёв: хранение, `ingestion`, каталог, `federation` и потребление. Для каждого слоя он показывает, какие требования собрать, какие есть решения и чем они различаются. Сквозной пример — вымышленный Hamerliva Bank, который переходит на Iceberg.

Главная мысль книги: инструменты в каждом слое можно менять, потому что данные хранятся один раз в открытом формате. Поэтому выбор начинают не с продукта, а с аудита и проверяемых требований. А после запуска таблицы нужно обслуживать: без `compaction` и удаления устаревших snapshot они медленно деградируют.

## Что нужно знать заранее

- SQL: таблицы, фильтры, соединения, `INSERT` и `DELETE`.
- Что такое хранилище данных и `data lake`. Обзор архитектур есть в конспекте [Deciphering Data Architectures](/book-summaries/engineering/deciphering-data-architectures/).
- Базовое представление об объектном хранилище (S3) и файлах Parquet.
- Для практики главы 3 — умение запускать Docker Compose. Наши скрипты требуют только Python.
- Внутреннее устройство Iceberg подробнее описано в конспекте [Apache Iceberg: The Definitive Guide](/book-summaries/engineering/apache-iceberg-the-definitive-guide/), где Alex Merced тоже соавтор.

## Зачем читать

- Понять, из каких слоёв состоит `lakehouse` и какую задачу решает каждый из них.
- Научиться готовить переход: опрос команд, технологический аудит, требования и `road show` плана.
- Сравнить реальные продукты: хранилища S3, MinIO и Ceph, инструменты загрузки, каталоги Polaris, Nessie и Glue, движки Dremio и Trino.
- Узнать, как подключить к одним таблицам BI, ноутбуки, ML и AI-агентов через MCP.
- Получить план обслуживания и эксплуатации: `compaction`, удаление snapshot, удаление данных по закону, аварийное восстановление.

## Как устроена книга

| Часть | Главы | О чём |
|---|---|---|
| 1. Ценность lakehouse на Iceberg | 1–3 | История платформ данных, устройство Iceberg и пять слоёв `lakehouse`, локальный стенд на Docker. |
| 2. Проектирование архитектуры | 4–9 | Аудит и требования, затем по главе на каждый слой: хранение, `ingestion`, каталог, `federation`, потребление. |
| 3. Эксплуатация lakehouse | 10–11 | Обслуживание таблиц, оркестрация, мониторинг, аудит, безопасное удаление и восстановление. |

Первая часть объясняет, зачем нужен Iceberg, и даёт общую модель из пяти слоёв. Вторая часть идёт по этой модели слой за слоем, и каждая глава опирается на требования из аудита в главе 4. Третья часть показывает, что нужно делать, когда платформа уже работает.

## Главные идеи

| Идея | Глава |
|---|---|
| `Lakehouse` соединяет дешёвое хранение `data lake` с надёжностью хранилища данных. | [1. Мир lakehouse](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/01-world-of-lakehouse/) |
| Iceberg — слой метаданных над файлами: snapshot, `time travel`, отсечение файлов по статистике. | [2. Apache Iceberg и lakehouse](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/02-iceberg-and-lakehouse/) |
| Переход начинают с аудита и проверяемых требований, а не с выбора продукта. | [4. Подготовка к переходу на Iceberg](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/04-preparing-move/) |
| Почти всегда хранение — это объектное хранилище с S3 API и файлами Parquet. | [5. Выбор слоя хранения](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/05-storage-layer/) |
| Модель загрузки (`batch`, `micro-batch`, `streaming`) выбирают по свежести и объёму данных. | [6. Слой ingestion](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/06-ingestion-layer/) |
| Каталог координирует фиксации, а REST-спецификация даёт одинаковое поведение всем движкам. | [7. Слой каталога](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/07-catalog-layer/) |
| Не все данные нужно копировать в Iceberg: `federation` читает их на месте. | [8. Слой federation](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/08-federation-layer/) |
| Таблицы хранятся один раз, а `semantic layer` даёт всем инструментам одни и те же метрики. | [9. Слой потребления](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/09-consumption-layer/) |
| Без `compaction` и удаления устаревших snapshot таблицы тормозят, а хранилище дорожает. | [10. Обслуживание lakehouse на Iceberg](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/10-maintenance/) |
| Данные пропадают с диска только после всех шагов: `DELETE`, `compaction`, expire и очистки. | [11. Iceberg в эксплуатации](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/11-operationalizing/) |

## Как читать

- **Новичок.** Читайте главы 1–3 по порядку: они дают общую картину. Затем переходите к главе 5 и главе 10, чтобы понять хранение и обслуживание.
- **Analytics engineer.** Начните с глав 2 и 9, потому что там описаны snapshot, `semantic layer` и подключение BI. Глава 8 объяснит, как читать данные вне Iceberg.
- **Data engineer.** Важнее всего главы 6, 7, 10 и 11: загрузка, каталог, обслуживание и эксплуатация. Главу 5 читайте, если сами выбираете хранилище.
- **Руководитель или архитектор.** Главное здесь — глава 4 об аудите и требованиях, а также сравнения продуктов в главах 5–9. Глава 1 поможет объяснить переход бизнесу.

## Как работать с практикой

В книге практика идёт на стенде в Docker: MinIO, Spark, Nessie, Dremio и Superset. Мы пересказываем этот стенд в главе 3. Наши примеры показывают те же идеи проще: они работают на PyIceberg с локальным каталогом SQLite, а таблицы читают через DuckDB. Скрипты, версии и команды запуска лежат в папке `scripts/iceberg-lakehouse-code/` репозитория сайта.

## Разбор по главам

| Глава | О чём |
|---|---|
| [1. Мир lakehouse](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/01-world-of-lakehouse/) | Как платформы данных пришли от хранилищ к `lakehouse` и почему Hive не хватило. |
| [2. Apache Iceberg и lakehouse](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/02-iceberg-and-lakehouse/) | Как устроены метаданные Iceberg и из каких пяти слоёв состоит `lakehouse`. |
| [3. Практика с Apache Iceberg](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/03-hands-on-iceberg/) | Как собрать `lakehouse` на ноутбуке: PostgreSQL, Spark, Iceberg, Dremio и Superset. |
| [4. Подготовка к переходу на Iceberg](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/04-preparing-move/) | Как провести аудит, собрать требования и согласовать план с командами. |
| [5. Выбор слоя хранения](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/05-storage-layer/) | Чем различаются блочные и объектные хранилища и как выбрать продукт под требования. |
| [6. Слой ingestion](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/06-ingestion-layer/) | Как загружать данные пакетами и потоком, обрабатывать плохие записи и выбрать инструмент. |
| [7. Слой каталога](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/07-catalog-layer/) | Что делает каталог, как работает фиксация и какой каталог выбрать. |
| [8. Слой federation](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/08-federation-layer/) | Как читать данные вне Iceberg и чем различаются Dremio и Trino. |
| [9. Слой потребления](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/09-consumption-layer/) | Как BI, ноутбуки, ML и AI-агенты подключаются к одним таблицам. |
| [10. Обслуживание lakehouse на Iceberg](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/10-maintenance/) | Зачем нужны `compaction`, удаление устаревших snapshot и таблицы метаданных. |
| [11. Iceberg в эксплуатации](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/11-operationalizing/) | Как автоматизировать обслуживание, проводить аудит, удалять данные и восстанавливаться после аварий. |
