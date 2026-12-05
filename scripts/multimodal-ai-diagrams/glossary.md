# Глоссарий: Data Engineering for Multimodal AI (Vasundra Srinivasan)

Единые слова для всех глав. Правила — в навыке `book-summary`, раздел «Glossary first».
Колонка «Как пишем»: термин в обратных кавычках = оставляем английским; обычное слово = пишем по-русски (английский в скобках при первом упоминании).
Колонка «Не писать»: варианты, которые `check.py --glossary` считает ошибкой.
Формы взяты из глоссариев других книг (AI Engineering, Redefining Data Engineering with AI, DDIA, Flink, Iceberg, DataOps). Формы из `scripts/ru-proofread/calques.tsv` главнее: например, `pipeline`, не «пайплайн».

## Общие

| English | Как пишем | Не писать | Пояснение |
|---|---|---|---|
| multimodal AI | мультимодальный AI | мультимодальный ИИ, мультимодальный искусственный интеллект | Системы, которые работают сразу с несколькими видами данных: текст, картинки, аудио, видео, сенсоры |
| modality | `modality` | модальность | Один вид данных: текст, изображение, аудио, видео, телеметрия. Во множественном числе: `modalities` |
| data pipeline | `pipeline` | пайплайн, конвейер данных | Цепочка шагов, которая переносит и преобразует данные |
| embedding | `embedding` | эмбеддинг, вложение | Числовой вектор, который передаёт смысл данных |
| embedding space | пространство `embedding` | эмбеддинг-пространство | Общее векторное пространство, где близкие по смыслу объекты лежат рядом |
| encoder | `encoder` | энкодер, кодировщик | Часть модели, которая превращает вход в вектор. Для каждой `modality` свой |
| fusion | `fusion` | слияние, фьюжн | Объединение признаков или решений из разных `modalities` в одно представление |
| early fusion | `early fusion` | раннее слияние | Объединяем сырые данные или низкоуровневые признаки до модели |
| late fusion | `late fusion` | позднее слияние | Каждая `modality` обрабатывается отдельно, объединяем результаты в конце |
| hybrid fusion | `hybrid fusion` | гибридное слияние | Часть `modalities` объединяем рано, часть поздно |
| cross-modal | `cross-modal` | кросс-модальный, межмодальный | Связь между разными `modalities`: `cross-modal retrieval`, `cross-modal alignment` |
| missing modality | `missing modality` | пропавшая модальность | Одна из `modalities` не пришла: сломался сенсор, нет аудио |
| temporal alignment | `temporal alignment` | временное выравнивание, синхронизация по времени | Привязка данных разных `modalities` к одной временной оси |
| foundation model | `foundation model` | базовая модель, фундаментальная модель | Большая универсальная модель, которую адаптируют под задачи |
| agentic | `agentic` | агентный, агентский | Система, где модель сама выбирает шаги и вызывает инструменты |
| inference | `inference` | инференс, вывод модели | Расчёт ответа уже обученной моделью |
| retraining | переобучение (`retraining`) | ретрейнинг | Повторное обучение модели на новых данных |
| context window | `context window` | контекстное окно | Максимум токенов, которые модель видит за раз |
| guardrails | `guardrails` | ограждения, перила | Проверки, которые не дают модели сделать опасное или неверное |
| human-in-the-loop | `human-in-the-loop` | человек в цикле, человек в петле | Человек подтверждает важные шаги системы |
| semantic layer | `semantic layer` | семантический слой | Слой над хранением и под интерфейсами решений: онтология, `entity resolution`, cross-modal integration |
| entity resolution | `entity resolution` | разрешение сущностей, сопоставление сущностей | Связывание разных ID одной сущности в разных системах |
| ontology | онтология | — | Описание типов сущностей и правил связей предметной области |
| knowledge graph | `knowledge graph` | граф знаний | Граф сущностей и связей |
| late-arriving data | `late-arriving data` | опоздавшие данные | Данные, которые приходят намного позже события |
| multimodal fabric | `multimodal fabric` | — | Cloud-native обработка всех `modalities` без semantic layer |
| microservices | микросервисы | — | Отдельный сервис на каждую `modality` |
| serverless | `serverless` | бессерверный | Вычисления без оплаты простоя |
| feedback loop | `feedback loop` | петля обратной связи | Возврат правок и сигналов drift в онтологию, признаки и обучение |
| MCP | MCP (Model Context Protocol) | — | Протокол agent-to-tool |
| A2A | A2A (Agent2Agent) | — | Протокол agent-to-agent |
| structured output | `structured output` | структурированный вывод | Ответ агента в виде типизированного JSON |
| vector-native storage | `vector-native storage` | векторное хранилище | Хранилище, созданное для `embedding` и поиска по сходству |
| HNSW | `HNSW` | — | Многослойный граф для ANN-поиска |
| IVF | `IVF` | — | Индекс по кластерам: ищем только в ближайших |
| DiskANN | DiskANN | — | ANN-индекс: граф в RAM, векторы на SSD |
| Matryoshka Representation Learning | `Matryoshka` | матрёшка | `Embedding`, который можно обрезать до меньшего числа измерений |
| binary quantization | `binary quantization` | бинарная квантизация | Один бит на число: память меньше в 32 раза |
| staged retrieval | поиск в три стадии (`staged retrieval`) | — | Фильтры метаданных, `ANN`, `reranking` |
| node pool | `node pool` | пул узлов | Группа узлов одного типа в Kubernetes |
| autoscaling | `autoscaling` | — | Автоматическое добавление и удаление мощности |
| data fabric | `data fabric` | — | Централизованный слой интеграции и управления данными |
| data mesh | `data mesh` | — | Данные принадлежат доменам и выдаются как продукты |
| federated governance | `federated governance` | федеративное управление | Общие правила, автономия доменов |
| hot / cold data | горячие / холодные данные (`hot` / `cold`) | — | Часто / редко используемые данные |
| context engineering | `context engineering` | контекстная инженерия | Проектирование всей информационной среды, на которой рассуждает модель |
| multimodal context intelligence | контекстный интеллект | — | Архитектура данных, которая даёт синхронное, проверяемое состояние сессии |
| platform archetype | архетип платформы | — | Один из трёх типов платформ: управляемая, составная, потоковая |
| managed AI platform | управляемая платформа | — | Платформа прячет парсинг, `embedding`, поиск и контроль за одним API |
| composable architecture | составная архитектура | композитная архитектура | Каждый слой pipeline строит и эксплуатирует команда |
| representation layer | слой представления | — | Превращает сырые артефакты в типизированные объекты с общей схемой |
| temporal state assembly | сборка состояния во времени | — | Состояние сессии обновляется событиями по `event time` |
| selective context retrieval | выборочное получение контекста | — | В модель идёт только состояние, нужное для текущего решения |
| decision bundle | `decision bundle` | пакет решения | Ограниченный воспроизводимый пакет контекста для одного решения |
| hot store / cold store | `hot store` / `cold store` | — | Быстрое хранилище текущего состояния / хронология для аудита |
| event log | журнал событий | — | Только дописываемый лог событий с ключом `session_id` |
| context budget | бюджет контекста | — | Лимит размера пакета по токенам и задержке |
| KYC / AML | `KYC` / `AML` | — | Проверка клиента / правила против отмывания денег |
| ELT | `ELT` | — | Extract, load, потом transform: сырые данные хранятся, преобразуем по требованию |
| ETL | `ETL` | — | Transform до записи в хранилище |
| dead letter queue | `dead letter queue` (`DLQ`) | очередь мёртвых писем | Очередь для записей, которые не прошли проверку, с кодом причины |
| reason code | код причины | — | Текст, почему запись попала в `DLQ` |
| reprocessing | `reprocessing` | репроцессинг | Повторная попытка для записей из `DLQ` после правки |
| re-embedding | `re-embedding` | пере-эмбеддинг | Пересчёт `embedding` старых данных новой моделью |
| backfill | `backfill` | бэкфилл | Дозагрузка или пересчёт исторических данных |
| lakehouse (raw layer) | `raw layer` | — | Слой, где данные лежат как пришли и не меняются |
| curation | `curation` | курирование | Отбор входящих данных: фильтр, проверка, приоритет |
| annotation | `annotation` | — | Разметка данных метками |
| taxonomy | таксономия | — | Единый набор меток для всех `modalities` |
| representation engineering | построение представлений | репрезентация | Преобразование сырого сигнала в структурированные признаки и `embedding` |
| circuit breaker | `circuit breaker` | предохранитель | Останавливает `pipeline` и зовёт человека |
| policy agent | `policy agent` | агент политик | Агент, который меняет параметры `pipeline` внутри `guardrails` |
| ByteEats | ByteEats | — | Вымышленная облачная кухня, сквозной пример главы |
| tensor | `tensor` | — | Многомерный числовой массив. Вектор — `tensor` с rank 1 |
| point-in-time correctness | `point-in-time correctness` | — | Модель видит только признаки, существовавшие на момент предсказания |
| feature mesh | `feature mesh` | сетка признаков | Федерация хранилищ по `modality` с общим реестром и метаданными |
| multimodal lakehouse | `multimodal lakehouse` | мультимодальное озерохранилище | `Lakehouse`, где все `modalities` и векторный поиск встроены в хранение |
| FSaaS | `FSaaS` | — | Feature store as a service: облачный `feature store` |
| ego vehicle | ego vehicle | — | Сам беспилотник, который принимает решения |
| SNR | SNR | — | Отношение сигнал-шум: оценка качества сигнала |
| cache | кэш | — | Быстрая копия данных или результатов рядом с потребителем |
| TTL | `TTL` | время жизни кэша | Сколько живёт запись в кэше |
| cache key | ключ кэша | — | Идентификатор записи: вышка, `modality`, окно времени, версия модели |
| eviction | вытеснение (eviction) | эвикшн | Какую запись удалить, когда кэш полон |
| edge cache / hot cache / persistent cache | edge-кэш / hot-кэш / persistent-кэш | edge cache, hot cache | Три зоны кэша: рядом с агентом, в памяти облака, в `object storage` |
| object storage | `object storage` | — | Хранилище файлов-объектов (S3, GCS) |
| tiering | `tiering` | тиринг | Уровни хранения: горячие, тёплые, холодные данные |
| graph database | графовая база (`graph database`) | — | База, где данные хранятся как узлы и рёбра |
| root cause analysis | анализ первопричины | RCA | Поиск причины сбоя по связанным фактам |
| digital twin | `digital twin` | цифровой двойник | Цифровая модель сети для симуляции |
| nearest neighbor (exact) | KNN | — | Точный поиск ближайших соседей |
| top-k | top-k | топ-к | k лучших совпадений |
| recall | полнота (recall) | — | Какую долю настоящих ближайших соседей нашёл поиск |
| event-time alignment | выравнивание по `event time` | — | Данные склеиваем по времени события, не по времени прихода |
| tumbling / sliding window | `tumbling window` / `sliding window` | — | Окна без перекрытия / с перекрытием и шагом (hop) |
| allowed lateness | допустимое опоздание (`lateness`) | — | Сколько после `watermark` ещё принимаем запись |
| side output | `side output` | побочный выход | Отдельный выход потока для опоздавших и плохих записей |
| inference router | `inference router` | маршрутизатор инференса | Выбирает путь `inference` для записи |
| lambda / kappa architecture | `lambda` / `kappa` architecture | лямбда-архитектура | Batch и speed рядом / один лог и `replay` |
| input drift, cross-modal drift, latency-induced drift, semantic drift, contextual drift | input drift, cross-modal drift, latency-induced drift, semantic drift, contextual drift | — | Пять видов `drift` главы 7 |
| shadow / canary | `shadow` / `canary` | теневой режим | Новая модель считает на живом трафике, ответы не используются / получает малую долю |
| OTA | `OTA` | обновление по воздуху | Выкладка модели на устройства по сети |
| edge tier / cloud tier | `edge` / `cloud` | граничный уровень | Устройство у источника / центральные сервисы |
| FedAvg, FedProx | `FedAvg`, `FedProx` | — | Алгоритмы объединения обновлений в `federated learning` |
| entropy (модели) | `entropy` | энтропия | Мера неуверенности предсказания |
| align_gap | `align_gap` | — | Разница `event time` между склеенными записями |
| ForgeSense | ForgeSense | — | Вымышленная компания из книги: строит `LBM` для робототехники |
| LBM (large behavior model) | `LBM` (large behavior model) | большая модель поведения | Как LLM, но для данных сенсоров: решает задачи робототехники |
| COW (copy-on-write) | `COW` (copy-on-write) | — | Изменение создаёт новую версию данных, старая остаётся |
| GitOps | `GitOps` | — | Выкладка управляется состоянием в Git |
| shadow inference | `shadow inference` | теневой вывод | Новая модель считает на живых данных, но её ответы не видят пользователи |
| progressive rollout | `progressive rollout` | постепенная выкладка | Трафик на новую версию растёт ступенями |
| Fréchet distance | расстояние Фреше | — | Мера различия двух наборов `embedding` (видео) |
| KL divergence | KL-дивергенция | расхождение Кульбака-Лейблера | Мера различия двух распределений (спектрограммы аудио) |
| perplexity | `perplexity` | перплексия | Мера «удивления» модели текстом |
| drift sentinel | `drift sentinel` | сторож дрейфа | Проверка drift для одной `modality` |
| alignment DAG | `alignment DAG` | — | Версионируемый граф шагов, который связывает `modalities` по времени |
| IMU | `IMU` | — | Сырые показания акселерометра и гироскопа |
| INS | `INS` | — | Навигационные данные: позиция, скорость, ориентация |
| monorepo | `monorepo` | монорепозиторий | Один репозиторий для всего кода, схем и конфигурации |
| experiment tracker | `experiment tracker` | трекер экспериментов | Журнал запусков обучения: data, code, config |
| scaling profile | профиль масштабирования | — | Связь между входом, нагрузкой на вычисления и сигналом автомасштабирования для одной `modality` |
| spot / preemptible instance | `preemptible` instance | спот-инстанс | Дешёвый узел, который облако может забрать без предупреждения |
| model parking | `model parking` | — | Модель убрана из памяти GPU, но поднимается за секунды из хранилища |
| inference tiering | `inference tiering` | тиринг инференса | Запросы делят на классы срочности и отправляют в разные пулы |
| continuous batching | `continuous batching` | непрерывный батчинг | Движок добавляет новые запросы в батч на лету |
| paged attention | `paged attention` | страничное внимание | KV cache лежит страницами: память не фрагментируется |
| KV cache | `KV`-кэш | KV cache, кэш ключей и значений | Сохранённые промежуточные тензоры внимания, чтобы не считать их заново |
| prefill / decode | `prefill` / `decode` | — | Фаза чтения промпта (много вычислений) / фаза генерации токенов (упор в память) |
| speculative execution | `speculative execution` | спекулятивное выполнение | Медленной задаче запускают копию на другом executor, берут быстрейшую |
| broadcast join | `broadcast join` | широковещательное соединение | Малая таблица копируется на каждый executor, shuffle не нужен |
| shuffle | `shuffle` | перемешивание | Обмен данными между executors по сети |
| straggler | `straggler` | — | Задача, которая работает намного дольше остальных |
| data loader | `data loader` | — | Компонент, который подаёт данные в обучение, чтобы GPU не простаивал |
| fault tolerance | отказоустойчивость | — | Система переживает сбой узла или задачи |
| DAG | `DAG` | — | Граф стадий: узел это шаг, ребро это зависимость |
| TCO | `TCO` | — | Полная стоимость владения системой, включая эксплуатацию |
| cold start | `cold start` | — | Первая обработка запроса на контейнере, который ещё не поднят |
| prewarming | `prewarming` | предпрогрев | Контейнер и модель поднимают заранее, до прихода запроса |
| VLM | `VLM` (vision-language model) | — | Модель, которая вместе обрабатывает картинки и текст |
| inference engineering | `inference engineering` | инженерия инференса | Проектирование multimodal pipeline, который работает в реальном мире при ограничениях на latency, безопасность и надёжность |
| modal contract | `modal contract` | модальный контракт | Договор для каждой `modality`: форма входа, качество, допустимая latency |
| canonical pipeline | канонический `pipeline` | — | Пять подсистем real-time inference |
| scene text recognition | `scene text recognition` | распознавание текста сцены | Современный OCR: читает текст на фото и в кадре |
| multistage inference | многостадийный `inference` | — | Выход одной модели становится входом следующей |
| shadow evaluation | `shadow evaluation` | теневая оценка | Кандидат работает на реальном трафике, но его ответы никто не видит |
| promotion | продвижение (`promotion`) | — | Перевод кандидата в production после победы по всем метрикам |
| composite manifest | `composite manifest` | составной манифест | Один файл с версиями всех частей: encoders, fusion, preprocessing, ontology, serving |
| fallback | `fallback` | запасной вариант | Запасной режим, например без одной `modality` |
| rollback | `rollback` | — | Возврат к последнему хорошему manifest |
| graceful degradation | `graceful degradation` | плавная деградация | Система теряет часть функций, но не падает целиком |
| LBM | `LBM` (large behavior model) | — | Модель, которая рассуждает о поведении во времени |
| context cache | `context cache` | кэш контекста | Состояние сессии между шагами LBM |
| PSI | `PSI` (population stability index) | — | Метрика расхождения двух распределений |
| action validation gate | `action validation gate` | — | Проверка предсказания перед отправкой на моторы робота |
| governance | управление (`governance` в скобках при первом упоминании) | — | Правила, роли и проверки, которые держат данные и модели под контролем |
| responsible AI | ответственный AI (`responsible AI`) | ответственный ИИ | Справедливость, объяснимость и устойчивость как требования к системе |
| metadata catalog | каталог метаданных (`metadata catalog`) | — | Система с описанием всех активов: источник, `modality`, теги, связи |
| data sovereignty | `data sovereignty` | суверенитет данных | Данные остаются под юрисдикцией своего региона |
| right to erasure | право на удаление (`right to erasure`) | — | Требование удалить данные человека, включая производные |
| model card / datasheet | `model card` / `datasheet` | карточка модели | Описание модели / описание датасета |
| prompt injection | `prompt injection` | инъекция промпта | Скрытые инструкции во входе |
| data poisoning | `data poisoning` | отравление данных | Вредные образцы в обучающих данных (в тексте можно писать «отравление данных» только с `data poisoning` в скобках при первом упоминании) |
| RBAC | `RBAC` | — | Доступ по ролям |
| PHI | `PHI` | — | Защищённые медицинские данные |
| lane | `lane` | — | Отдельный путь одной `modality`: свой приём, `encoder`, очередь |
| fusion bus | `fusion bus` | шина слияния | Точка, где `lanes` сходятся и принимаются только записи с контрактом |
| shadow mode | `shadow mode` | теневой режим | Новая часть работает рядом с боевой, но не влияет на решения |
| runbook | `runbook` | регламент | Описанная последовательность действий по алерту |
| session affinity | `session affinity` | привязка сессии | Все события сессии идут в один регион |
| dual-support | `dual-support` | двойная поддержка | Старая и новая версии работают вместе до миграции |
| readiness gate | `readiness gate` | шлюз готовности | Условие, при котором шаг может стартовать |
| control plane | `control plane` | плоскость управления | Общие схемы, веса и правила для всех регионов |
| copilot | `copilot` | второй пилот | Помощник, который подсказывает оператору |

## Приём и обработка данных

| English | Как пишем | Не писать | Пояснение |
|---|---|---|---|
| ingestion | `ingestion` | инжест, инджестинг | Приём данных из источников в платформу |
| batch / stream | пакетная / потоковая обработка (`batch` / `stream`) | — | Данные обрабатываются порциями или по одной записи |
| stream processing | потоковая обработка (`stream processing`) | стриминг | Обработка событий сразу, как они пришли |
| event time / processing time | `event time` / `processing time` | время процессинга | Когда событие произошло / когда его обработал `pipeline` |
| watermark | `watermark` | водяной знак, вотермарк | Отметка: события старше неё больше не ждём |
| backpressure | `backpressure` | обратное давление, противодавление | Медленный получатель тормозит отправителя |
| idempotency | идемпотентность | — | Повторный запуск не меняет результат и не дублирует строки |
| replay | `replay` | реплей, повторное воспроизведение | Повторная обработка записанных событий |
| telemetry | `telemetry` | — | Поток метрик, логов и сигналов сенсоров от устройств и сервисов |
| data drift | `drift` | дрейф | Незаметное изменение данных, схемы или поведения модели |
| schema evolution | `schema evolution` | — | Изменение схемы данных с сохранением совместимости |
| schema registry | `schema registry` | реестр схем | Сервис, который хранит схемы и проверяет их эволюцию |
| data contract | `data contract` | контракт данных | Договор между производителем и потребителем данных о схеме и качестве |

## Признаки, хранение, поиск

| English | Как пишем | Не писать | Пояснение |
|---|---|---|---|
| feature engineering | `feature engineering` | инженерия признаков | Создание признаков из сырых данных для модели |
| feature store | `feature store` | хранилище признаков | Общее хранилище признаков для обучения и `inference` |
| online / offline store | `online store` / `offline store` | онлайн-хранилище | Быстрое хранилище для `inference` / большое хранилище для обучения |
| training-serving skew | `training-serving skew` | перекос обучения и подачи | Признаки при обучении и в проде считаются по-разному |
| data lakehouse | `lakehouse` | озерохранилище, дом у озера | Файлы озера плюс таблицы и транзакции хранилища |
| provenance | `provenance` | происхождение, провенанс | Откуда данные взялись и как их меняли |
| data lineage | `lineage` | линидж, происхождение данных | Граф: откуда пришли данные и куда пошли |
| vector database | векторная база (`vector database`) | векторное хранилище | Хранилище `embedding` для поиска по сходству |
| ANN | `ANN` (приближённый поиск ближайших соседей) | — | Быстрый поиск близких векторов без сверки со всеми |
| hybrid search | гибридный поиск (`hybrid search`) | — | Поиск по ключевым словам и по смыслу вместе |
| reranking | `reranking` | реранкинг, переранжирование | Повторная сортировка найденных результатов по точности |
| chunking | `chunking` | чанкинг, нарезка | Разбиение документа на куски (`chunk`) для поиска |
| RAG | `RAG` | — | Модель отвечает с опорой на найденные документы |

## MLOps, выкладка, управление

| English | Как пишем | Не писать | Пояснение |
|---|---|---|---|
| model registry | `model registry` | реестр моделей | Хранилище версий модели и их статусов |
| model serving | `serving` модели | подача модели, сервинг | Запуск модели как сервиса для запросов |
| canary deployment | `canary` | канарейка, канареечный релиз | Новая версия сначала получает малую долю трафика |
| A/B testing | `A/B testing` | А/Б-тестирование, сплит-тест | Две версии показывают разным группам и сравнивают |
| quantization | `quantization` | квантизация | Меньше бит на параметр: модель меньше и быстрее |
| edge inference | `edge inference` | граничный инференс | `Inference` на устройстве рядом с источником данных |
| throughput / latency | пропускная способность (`throughput`) / задержка (`latency`) | латентность | Сколько данных проходит за время / как быстро приходит ответ |
| tail latency | `tail latency` | хвостовая задержка | Задержка самых медленных запросов, например p99 |
| observability | `observability` | наблюдаемость, обсервабилити | Видеть состояние `pipeline` и модели по метрикам, логам и проверкам |
| PII | `PII` | — | Персональные данные, по которым можно опознать человека |
| differential privacy | `differential privacy` | дифференциальная приватность | Добавляем шум, чтобы по результату нельзя было узнать отдельного человека |
| federated learning | `federated learning` | федеративное обучение | Устройства учат копии модели на своих данных, потом результаты объединяют |
| data residency | `data residency` | резидентность данных | В какой стране хранятся и обрабатываются данные |
| explainability | `explainability` | объяснимость | Можно объяснить, почему модель дала такой ответ |
| bias / fairness | смещение (`bias`) / справедливость (`fairness`) | предвзятость | Систематический перекос в данных или модели / равное отношение к группам |
