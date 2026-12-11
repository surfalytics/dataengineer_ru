---
title: "Kafka for Architects — конспект книги"
head:
  - tag: title
    content: "Kafka для архитектора: конспект книги на русском | Инжиниринг Данных"
description: "Подробный конспект книги Kafka for Architects на русском: topic и партиции, producer и consumer, data contracts, паттерны, Kafka Streams, KRaft. 12 глав."
author: "Katya Gorshkova"
about: "Kafka глазами архитектора: `topic` и партиции, `producer` и `consumer`, `data contract`, паттерны интеграции, Kafka Streams, KRaft, безопасность, эксплуатация и `disaster recovery`. 12 глав"
sidebar:
  order: 0
  label: "Обзор книги"
tags:
  - books
  - kafka
  - streaming
---

**Kafka for Architects: Event-driven architecture, logs, microservices, real-time event processing** — книга Кати Горшковой (Manning, 2026), предисловие написал Виктор Гамов. Автор смотрит на Kafka не глазами программиста, а глазами архитектора. Её интересует не то, как вызвать API, а то, какие решения нужно принять до запуска и что они будут стоить потом. В книге 12 глав в трёх частях.

> Это подробный пересказ на русском, а не перевод. За полным текстом идите в оригинал.

📥 [Скачать конспект в EPUB](/downloads/kafka-for-architects.epub) — для телефона и электронной книги.

![Карта книги: 12 глав в трёх частях — основы Kafka, задачи для Kafka и проекты на Kafka](/assets/kafka-for-architects/ch00-book-map.png)

Читайте карту по колонкам слева направо. Первая часть объясняет, как устроены кластер, `producer` и `consumer`. Вторая показывает, какие задачи Kafka решает хорошо, а какие плохо, и как проектировать события, интеграцию и потоковую обработку. Третья часть о том, как запустить Kafka в компании, вести проект и эксплуатировать кластер.

## О чём книга простыми словами

В большой компании десятки систем обмениваются данными. Если каждая система вызывает другие напрямую, связей становится слишком много, а ночные загрузки идут часами. Поэтому Kafka предлагает другую модель: сервис публикует событие в общий журнал, а все, кому оно нужно, читают его сами и в своём темпе. Отправитель при этом не знает, кто и когда прочитает его событие.

Запустить Kafka просто, а получить от неё пользу трудно. Например, число партиций, выбор ключа, настройки `acks`, формат схем и правила их изменения выбирают в начале проекта, а менять их потом дорого. Поэтому автор разбирает каждое такое решение: какие у него варианты, чем приходится платить и когда Kafka вообще не нужна.

Через всю книгу идёт один пример: вымышленная страховая компания Northwind Insurance строит проект Customer 360. Это операционное хранилище данных (`ODS`) с полной картиной о каждом клиенте. В каждой главе команда сталкивается с новым вопросом, например с выбором ключа партиционирования или с `disaster recovery`, и решает его на этом примере.

## Что нужно знать заранее

- **Что такое база данных и сервис с API.** Книга сравнивает Kafka с вызовами по запросу и с обычными очередями.
- **Основы распределённых систем:** репликация, лидер и последователи, `eventual consistency`. Если их нужно освежить, прочитайте [конспект Designing Data-Intensive Applications](/book-summaries/engineering/designing-data-intensive-applications/).
- **Что такое потоковая обработка.** Обзор есть на [нашей странице о потоковой обработке](/processing/streaming/).
- **Python на уровне чтения кода.** Примеры в главах запускаются на Python и Kafka в Docker.

## Зачем читать

- Чтобы понять, как партиции, ключи и репликация задают порядок, скорость и надёжность данных.
- Чтобы знать, какие настройки `producer` и `consumer` важны для архитектуры, а какие можно оставить по умолчанию.
- Чтобы спроектировать события и схемы так, чтобы их изменение не ломало чужие приложения.
- Чтобы выбрать паттерн: `CQRS`, `event sourcing`, `data mesh`, Kafka Connect или `outbox`, а также понять, когда Kafka лучше не брать.
- Чтобы подготовить Kafka к работе в компании: KRaft, облако или свои серверы, безопасность, GitOps и тесты.
- Чтобы знать, что мониторить, как обновлять кластер и как пережить потерю дата-центра.

## Как устроена книга

Книга идёт от устройства Kafka к задачам, которые она решает, а потом к работе с ней в реальной компании.

| Часть | Главы | О чём |
|---|---|---|
| 1. Основы Kafka | 1–4 | Событийная архитектура, `topic` и партиции, репликация, клиенты, `producer` и `consumer group` |
| 2. Задачи для Kafka | 5–8 | Где Kafka подходит и где нет, `data contract` и Schema Registry, паттерны интеграции, Kafka Streams, ksqlDB и Apache Flink |
| 3. Проекты на Kafka | 9–12 | KRaft, облако и безопасность, требования, GitOps и тесты, мониторинг и `disaster recovery`, будущее Kafka |

Первая часть даёт словарь, и без неё остальные главы читать трудно. Вторая часть опирается на неё: например, глава 6 о схемах использует сериализацию из главы 3. Третью часть можно читать отдельно, если вы уже знаете Kafka и готовите её к запуску в компании.

## Главные идеи

| Идея | Глава |
|---|---|
| Kafka связывает сервисы через события: один сервис публикует событие, много других реагируют на него независимо | [1. Kafka глазами архитектора](/book-summaries/engineering/kafka-for-architects/01-kafka-as-an-architect/) |
| Партиции дают параллельность, ключ держит связанные события в одной партиции и по порядку, а репликация защищает от потерь | [2. Архитектура данных в кластере Kafka](/book-summaries/engineering/kafka-for-architects/02-cluster-data-architecture/) |
| Поведение клиента целиком задают настройки, поэтому важные для других команд настройки нужно документировать | [3. Клиенты Kafka и отправка сообщений](/book-summaries/engineering/kafka-for-architects/03-clients-and-producing/) |
| Читать сложнее, чем писать: `consumer` сам решает, когда фиксировать `offset`, и работает в группе с другими | [4. Consumer-приложения](/book-summaries/engineering/kafka-for-architects/04-consumer-applications/) |
| Kafka выбирают по требованиям: она плохо подходит для очередей задач, глобального порядка и больших сообщений | [5. Kafka в реальных задачах](/book-summaries/engineering/kafka-for-architects/05-real-world-use-cases/) |
| `Broker` не знает, что лежит в сообщении, поэтому схему хранят в одном месте и меняют по правилам совместимости | [6. Data contracts](/book-summaries/engineering/kafka-for-architects/06-data-contracts/) |
| От потерь и дублей защищают идемпотентный `producer`, транзакции и `outbox`, а request-response через Kafka — плохая идея | [7. Паттерны взаимодействия через Kafka](/book-summaries/engineering/kafka-for-architects/07-interaction-patterns/) |
| События лучше соединять и считать, пока они идут по Kafka, в отдельном потоковом приложении | [8. Проектирование потоковых приложений](/book-summaries/engineering/kafka-for-architects/08-streaming-applications/) |
| По умолчанию Kafka ничего не защищает, поэтому шифрование и права доступа включают и настраивают сами | [9. Kafka в большой компании](/book-summaries/engineering/kafka-for-architects/09-kafka-in-enterprise/) |
| Без требований, структуры кластера в Git и тестов платформой быстро становится трудно управлять | [10. Организация проекта на Kafka](/book-summaries/engineering/kafka-for-architects/10-organizing-project/) |
| В своём дата-центре команда сама обновляет кластер, следит за метриками и готовится к потере площадки | [11. Эксплуатация Kafka](/book-summaries/engineering/kafka-for-architects/11-operating-kafka/) |
| Над Kafka растут low-code платформы, а под ней объектное хранилище заменяет диски | [12. Будущее Kafka](/book-summaries/engineering/kafka-for-architects/12-whats-next/) |

## Как читать

- **Новичок.** Читайте главы 1–4 по порядку, потому что они дают основу. Потом откройте главу 5: она объясняет, когда Kafka нужна, а когда нет.
- **Analytics engineer.** Начните с глав 1 и 2, затем прочитайте главу 6 о схемах и главу 8 о потоковой обработке. Так вы поймёте, откуда приходят данные и почему они меняются.
- **Data engineer.** Главы 2–4 объясняют порядок, надёжность и `consumer lag`. Глава 7 описывает Kafka Connect и CDC, а глава 8 — Kafka Streams, ksqlDB и Flink.
- **Руководитель.** Прочитайте главы 1 и 5, а потом главы 9–11: облако или свои серверы, процесс проекта, стоимость эксплуатации и `disaster recovery`.

## Как работать с практикой

В части глав есть раздел «Практика» с короткими примерами на Python. Код лежит в папке `scripts/kafka-for-architects-code/` в репозитории сайта. Kafka 4 в режиме KRaft и Schema Registry запускаются в Docker, а версии библиотек закреплены в `requirements.txt`. Как всё поднять, описано в `README.md` этой папки. Данные везде генерируются в коде, поэтому скачивать ничего не нужно.

## Разбор по главам

| Глава | На какой вопрос отвечает |
|---|---|
| [1. Kafka глазами архитектора](/book-summaries/engineering/kafka-for-architects/01-kafka-as-an-architect/) | Что такое событийная архитектура, из чего состоит экосистема Kafka и где её применяют в компании |
| [2. Архитектура данных в кластере Kafka](/book-summaries/engineering/kafka-for-architects/02-cluster-data-architecture/) | Как `topic`, партиции, ключи, сегменты и репликация определяют порядок и надёжность данных |
| [3. Клиенты Kafka и отправка сообщений](/book-summaries/engineering/kafka-for-architects/03-clients-and-producing/) | Как клиент подключается к кластеру, как `producer` выбирает партицию и что меняют `acks` и повторы |
| [4. Consumer-приложения](/book-summaries/engineering/kafka-for-architects/04-consumer-applications/) | Как работают `consumer group`, `offset` и `rebalance` и как не потерять и не задвоить сообщения |
| [5. Kafka в реальных задачах](/book-summaries/engineering/kafka-for-architects/05-real-world-use-cases/) | В каких сценариях Kafka хороша, где она не подходит и чем она отличается от других систем |
| [6. Data contracts](/book-summaries/engineering/kafka-for-architects/06-data-contracts/) | Как проектировать события, выбирать формат схем и менять их, не ломая получателей |
| [7. Паттерны взаимодействия через Kafka](/book-summaries/engineering/kafka-for-architects/07-interaction-patterns/) | Какие архитектурные паттерны Kafka поддерживает, как работает Kafka Connect и что дают транзакции |
| [8. Проектирование потоковых приложений](/book-summaries/engineering/kafka-for-architects/08-streaming-applications/) | Как устроены Kafka Streams, окна и состояние и когда брать ksqlDB или Apache Flink |
| [9. Kafka в большой компании](/book-summaries/engineering/kafka-for-architects/09-kafka-in-enterprise/) | Как KRaft хранит метаданные, где развернуть кластер и как его защитить |
| [10. Организация проекта на Kafka](/book-summaries/engineering/kafka-for-architects/10-organizing-project/) | Как собрать требования, оценить размер кластера, вести его в Git и тестировать приложения |
| [11. Эксплуатация Kafka](/book-summaries/engineering/kafka-for-architects/11-operating-kafka/) | Как обновлять кластер, что мониторить, какие настройки менять и как готовиться к аварии |
| [12. Будущее Kafka](/book-summaries/engineering/kafka-for-architects/12-whats-next/) | Куда идёт Kafka: low-code, WebAssembly и serverless, diskless `topic`, ML и AI-агенты |
