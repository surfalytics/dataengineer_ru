---
title: "Data Engineering for Multimodal AI — конспект книги"
head:
  - tag: title
    content: "Data Engineering for Multimodal AI: конспект | Инжиниринг Данных"
description: "Конспект книги Data Engineering for Multimodal AI на русском: данные для мультимодального AI, embedding, feature store, потоки, MLOps, serving. 12 глав."
author: "Vasundra Srinivasan"
about: "Данные для мультимодального AI: semantic layer, `data contract`, `embedding`, `fusion`, `feature store`, потоки и `drift`, MLOps, `serving`, `governance`. 12 глав"
sidebar:
  order: 0
  label: "Обзор книги"
tags:
  - books
  - ai
  - multimodal
  - mlops
---

**Data Engineering for Multimodal AI: Architecting Scalable Systems for Next-Generation AI Applications** — книга Vasundra Srinivasan (O'Reilly, 2026). Она о том, как построить данные для AI, который работает сразу с текстом, картинками, звуком, видео и сигналами сенсоров. Автор считает, что AI знает ровно столько, сколько ему даёт контекст, а контекст — это прежде всего задача data engineering, а не задача модели. В книге 12 глав, и каждая заканчивается практическим playbook.

> Это подробный пересказ на русском, а не перевод. За полным текстом идите в оригинал.

📥 [Скачать конспект в EPUB](/downloads/data-engineering-for-multimodal-ai.epub) — для телефона и электронной книги.

![Карта книги: 12 глав в трёх блоках — основа, путь данных и production, а глава 12 собирает их в одну систему](/assets/data-engineering-for-multimodal-ai/ch00-book-map.png)

Частей в книге нет, поэтому мы разбили главы на три блока. Первый блок объясняет, что мы строим и из каких архитектур выбираем. Второй ведёт данные по пути от приёма до признаков, хранения и потоков. Третий о том, как держать систему в production, а глава 12 собирает все части в одну систему.

## О чём книга простыми словами

Возьмём больницу. У неё есть таблицы EHR, рентгеновские снимки, заметки врачей и поток данных с датчиков реанимации. Каждый `pipeline` по отдельности работает правильно. Но модель не знает, что снимок, заметка и всплеск пульса относятся к одному пациенту и одному часу. Автор называет это главной причиной сбоев: мультимодальные системы ломаются не из-за слабых моделей, а из-за разрозненных данных.

Связь между `modalities` (`modality` — вид данных: текст, изображение, аудио, видео, сигнал сенсора) строит data engineer. Для этого служат `data contract`, `entity resolution`, общая ось времени, `embedding` в одном пространстве и `feature store`, где обучение и `inference` видят одни и те же признаки. Каждая глава показывает эти идеи на своей вымышленной компании: больница, соцсеть для покупок, кухня, беспилотные автомобили, агрохолдинг, роботы, контакт-центр.

Вторая половина книги о жизни системы после запуска. Данные со временем меняются (`drift`), поэтому модель нужно переобучать, а новую версию сначала проверять в тени (`shadow`). Нагрузка от разных `modalities` разная, и масштабировать их приходится по-разному. Наконец, система должна быть безопасной и объяснимой, иначе ей нельзя доверять.

## Что нужно знать заранее

- **Основы data engineering:** источник, `pipeline`, хранилище, `ETL` и `ELT`. Если нужна база, прочитайте [конспект Fundamentals of Data Engineering](/book-summaries/engineering/fundamentals-of-data-engineering/).
- **Базовые идеи ML и LLM:** что такое модель, обучение, `inference` и `embedding`. Хороший старт — [конспект AI Engineering](/book-summaries/ai/ai-engineering/).
- **Потоковая обработка:** `event time`, окна и опоздания. Основы есть на [странице о потоковой обработке](/processing/streaming/) и в [конспекте Stream Processing with Apache Flink](/book-summaries/engineering/stream-processing-with-apache-flink/).
- **Lakehouse и `object storage`:** см. [конспект Practical Lakehouse Architecture](/book-summaries/engineering/practical-lakehouse-architecture/).
- **SQL и Python на уровне чтения кода.** Практика в главах идёт на DuckDB и Python. Начните с [практики по SQL](/practice/sql/) и [практики по Python](/practice/python/).

## Зачем читать

- Чтобы понять, почему мультимодальная система ломается на стыках данных, а не в модели.
- Чтобы увидеть, как выбирать между векторной базой, `lakehouse`, графом и кэшем и как их сочетать.
- Чтобы разобраться в пяти архитектурах `fusion` и в том, как `feature store` убирает расхождение между обучением и `inference`.
- Чтобы научиться строить потоковый `pipeline`, который склеивает сигналы по времени события и замечает `drift`.
- Чтобы узнать, как масштабировать и выкатывать модели по `modality`: свой движок, свой сигнал для `autoscaling`, `canary` и `rollback`.
- Чтобы встроить `lineage`, защиту `PII` и `explainability` в архитектуру с самого начала.

## Как устроена книга

Главы идут в порядке жизненного цикла данных: от общей рамки к приёму данных, потом к эксплуатации.

| Блок | Главы | О чём |
|---|---|---|
| Основа: что строим | 1–3 | Semantic layer и `data contract`, пять слоёв архитектуры (векторная база, `lakehouse`, поиск, контейнеры, `data mesh`), три архетипа платформ и три системных паттерна |
| Путь данных | 4–7 | `Ingestion` и `ELT`, признаки и `fusion`, хранение и гибридный поиск, потоки, `drift` и edge |
| Production | 8–11 | MLOps по `modality`, масштабирование и стоимость, `serving` и `rollback`, `governance`, безопасность и `responsible AI` |
| Сборка | 12 | Сквозная система StreamKit: изолированные `lanes`, контракты, оркестрация, мониторинг по слоям, обновления без простоя |

Блоки опираются друг на друга. Первые три главы задают словарь и архитектуру, а главы 4–7 наполняют её данными. Главы 8–11 отвечают, как эта система живёт годами. Глава 12 возвращается ко всем темам сразу и показывает, как они работают вместе.

## Главные идеи

| Идея | Глава |
|---|---|
| Мультимодальные системы ломаются из-за разрозненных данных, а связь между `modalities` строит semantic layer | [1](/book-summaries/engineering/data-engineering-for-multimodal-ai/01-landscape/) |
| `Data contract` проверяет каждую запись при приёме: принять, отправить в карантин или отклонить | [1](/book-summaries/engineering/data-engineering-for-multimodal-ai/01-landscape/) |
| Под мультимодальным AI в проде стоят пять слоёв: векторная база, `lakehouse`, поиск, контейнеры и политика владения | [2](/book-summaries/engineering/data-engineering-for-multimodal-ai/02-data-architectures/) |
| Платформу выбирают по вопросу «где живёт сложность и сколько она стоит» | [3](/book-summaries/engineering/data-engineering-for-multimodal-ai/03-platforms-patterns/) |
| Сырые данные храним, а преобразуем позже (`ELT`), потому что модели `embedding` будут меняться | [4](/book-summaries/engineering/data-engineering-for-multimodal-ai/04-ingestion-transformation/) |
| Любая `modality` становится `tensor`, потом `embedding`, а `feature store` даёт обучению и `inference` одни и те же признаки | [5](/book-summaries/engineering/data-engineering-for-multimodal-ai/05-feature-engineering/) |
| Хранилище — это память агента, и его собирают из нескольких систем | [6](/book-summaries/engineering/data-engineering-for-multimodal-ai/06-storage-retrieval/) |
| Потоки склеивают по `event time`, а `drift` ловят на четырёх слоях мониторинга | [7](/book-summaries/engineering/data-engineering-for-multimodal-ai/07-streaming-adaptive/) |
| Каждую `modality` версионируют и проверяют отдельно, а переобучение запускает `drift` | [8](/book-summaries/engineering/data-engineering-for-multimodal-ai/08-mlops/) |
| Масштабирование асимметрично: у каждой `modality` свой движок, сигнал и бюджет | [9](/book-summaries/engineering/data-engineering-for-multimodal-ai/09-cloud-native-scaling/) |
| Модель на сервере — только 20% задачи, остальное — согласование, время и `observability` | [10](/book-summaries/engineering/data-engineering-for-multimodal-ai/10-deployment-serving/) |
| Доверие встраивают в архитектуру: `lineage`, защита данных и `explainability` работают автоматически | [11](/book-summaries/engineering/data-engineering-for-multimodal-ai/11-governance-security/) |
| Систему собирают так, чтобы отказ одной части не останавливал целое | [12](/book-summaries/engineering/data-engineering-for-multimodal-ai/12-end-to-end/) |

## Как читать

- **Новичок в AI:** читайте главы 1, 2 и 5 по порядку. Они дают словарь и показывают, как данные становятся признаками. Потом переходите к главе 12, чтобы увидеть систему целиком.
- **Analytics engineer:** главы 1, 4 и 6. В них `data contract`, `ELT` и хранение, то есть темы, близкие к вашей работе с хранилищем.
- **Data engineer:** вся книга по порядку. Если времени мало, начните с глав 4, 7 и 9: приём данных, потоки и масштабирование.
- **ML или MLOps-инженер:** главы 5, 8 и 10. Это признаки и `fusion`, жизненный цикл модели, `serving` и `rollback`.
- **Руководитель:** главы 1, 3 и 11. Они о том, почему проекты ломаются, как выбрать платформу по стоимости и как построить доверие к системе.

## Как работать с практикой

Каждая глава кончается playbook книги и нашей практикой. Код playbook из репозитория книги мы не запускаем: он требует облачных сервисов и скачивания моделей. Вместо этого на страницах есть маленькие примеры на Python и задания в DuckDB на сгенерированных данных. Все скрипты лежат в папке `scripts/multimodal-ai-code/` репозитория сайта, версии библиотек — в `requirements.txt`.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r scripts/multimodal-ai-code/requirements.txt
python3 scripts/multimodal-ai-code/ch01_contract.py
duckdb < scripts/multimodal-ai-code/ch01_manifest.sql
```

## Разбор по главам

| Глава | О чём |
|---|---|
| [1. Ландшафт данных для мультимодального AI](/book-summaries/engineering/data-engineering-for-multimodal-ai/01-landscape/) | Что нужно построить, чтобы данные разных `modalities` значили что-то вместе: semantic layer, `data contract`, `entity resolution` и девять стадий жизненного цикла |
| [2. Архитектуры данных для мультимодальных систем](/book-summaries/engineering/data-engineering-for-multimodal-ai/02-data-architectures/) | Из каких слоёв собрать платформу: векторная база, `lakehouse`, поиск в несколько стадий, Kubernetes, `data fabric` и `data mesh` |
| [3. Платформы и паттерны](/book-summaries/engineering/data-engineering-for-multimodal-ai/03-platforms-patterns/) | Какую платформу выбрать и какие паттерны нужны при любом выборе, на примере инвестиционной платформы Revault |
| [4. Приём и преобразование данных](/book-summaries/engineering/data-engineering-for-multimodal-ai/04-ingestion-transformation/) | Как данные входят в `pipeline`: три подхода к `ingestion`, `ELT`, `schema evolution`, `DLQ` и `annotation` на примере кухни ByteEats |
| [5. Feature engineering и feature store](/book-summaries/engineering/data-engineering-for-multimodal-ai/05-feature-engineering/) | Как превратить сигналы в признаки, объединить их через `fusion` и хранить в `feature store`, на данных Waymo |
| [6. Хранение и поиск данных](/book-summaries/engineering/data-engineering-for-multimodal-ai/06-storage-retrieval/) | Где хранить данные и как быстро их находить: слои хранения, векторные и графовые базы, гибридный поиск, кэш на `edge` |
| [7. Потоковая обработка и адаптивные системы](/book-summaries/engineering/data-engineering-for-multimodal-ai/07-streaming-adaptive/) | Как склеить потоки по `event time`, поймать `drift` и разделить работу между edge и cloud, на примере агрокомпании FieldSense |
| [8. MLOps для мультимодальных приложений](/book-summaries/engineering/data-engineering-for-multimodal-ai/08-mlops/) | Как годами держать модели в рабочем состоянии: версии данных, CI/CD, переобучение по `drift`, проверки и `observability` |
| [9. Масштабирование pipeline в облаке](/book-summaries/engineering/data-engineering-for-multimodal-ai/09-cloud-native-scaling/) | Как расти с нагрузкой и не платить лишнего: Beam, Spark и Ray, `autoscaling` по `modality`, стоимость GPU, serverless GPU |
| [10. Развёртывание и serving моделей](/book-summaries/engineering/data-engineering-for-multimodal-ai/10-deployment-serving/) | Как запустить модель в реальном мире: real-time `inference`, мониторинг, `canary`, `shadow` и `rollback` на примере роботов Eighteen Labs |
| [11. Управление, безопасность и ответственные практики](/book-summaries/engineering/data-engineering-for-multimodal-ai/11-governance-security/) | Как сделать систему, которой можно доверять: `lineage`, каталог метаданных, защита `PII`, `federated learning`, `bias` и `explainability` |
| [12. Сборка сквозных систем мультимодального AI](/book-summaries/engineering/data-engineering-for-multimodal-ai/12-end-to-end/) | Как собрать все части в одну систему, которая переживает отказ любой части, на примере контакт-центра StreamKit |
