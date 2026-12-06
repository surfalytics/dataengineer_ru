# Figures

| Глава | Figure | Идея | Наш файл | Статус |
|---|---|---|---|---|
| 0 | (наш) | Карта книги: 12 глав в пяти группах | ch00-book-map.png | own |
| 1 | (нет) | Шесть трендов ведут к децентрализации и data strategy | ch01-trends.png | redrawn (наша схема) |
| 1 | Figure 1-1 | 11 областей DAMA-DMBOK и главы книги | ch01-dama-map.png | redrawn |
| 1 | Figure 1-2 | Центральная команда как узкое место | ch01-central-bottleneck.png | redrawn |
| 1 | (нет) | Проблемы data warehouse и data lake | ch01-dwh-vs-lake.png | redrawn (наша схема) |
| 1 | Figure 1-3 | Big ball of mud, граф зависимостей | — | skipped: декоративный граф, идея описана текстом |
| 2 | 2-1 | Роли `data provider` и `consumer` | ch02-domain-types.png | redrawn (внутри схемы типов доменов) |
| 2 | 2-2 | Микросервисы | — | skipped: общая картинка, идея в тексте |
| 2 | 2-3, 2-4, 2-5 | Связи микросервисов, `service mesh`, продукт данных | ch02-service-mesh.png | redrawn (одна схема) |
| 2 | 2-6 | `value stream` и `business capability` | ch02-capability-chain.png | redrawn (часть цепочки) |
| 2 | 2-7 | `capability map` авиакомпании | — | skipped: пример-перечень, описан в тексте |
| 2 | 2-8, 2-9 | Bounded context и экземпляры `capability` | ch02-capability-chain.png | redrawn |
| 2 | 2-10 | Generic и shared `capability` | ch02-shared-capability.png | redrawn (два способа делить владение) |
| 2 | 2-11 .. 2-14 | Source-aligned, consumer-aligned, aggregate, constructor | ch02-domain-types.png | redrawn (одна схема) |
| 3 | Figure 3-1, 3-2 | Data mesh: полностью федеративная топология, прямые связи | ch03-peer-vs-hub.png (левая часть) | redrawn |
| 3 | Figure 3-3, 3-4 | Управляемая топология: центральный слой распространения | ch03-peer-vs-hub.png (правая часть) | redrawn |
| 3 | Figure 3-5...3-9 | Частично федеративная, по цепочке ценности, крупные, крупные частично управляемые, централизованная | ch03-topologies.png | redrawn (одна схема вместо пяти) |
| 3 | Figure 3-10 | Смесь топологий в одной компании | ch03-topologies.png (подпись под схемой) | skipped: идея сказана в подписи и тексте |
| 3 | Figure 3-11, 3-12 | Минимальная схема: один data landing zone и один management landing zone | ch03-single-landing-zone.png | redrawn |
| 3 | Figure 3-13...3-15 | Где хранить data products: по хранилищу на домен или общее | — | skipped: показано таблицей в тексте |
| 3 | Figure 3-16...3-19 | Source/consumer-aligned, hub, несколько data landing zones, несколько management zones | — | skipped: описано текстом и таблицей, 4 схемы на главу максимум |
| 3 | Figure 3-20 | Oceanic Airlines: три data landing zone и одна management zone | ch03-oceanic.png | redrawn |
| 4 | 4-1 | Два взгляда: логический `data product` и физические наборы данных | ch04-logical-product.png | redrawn |
| 4 | 4-2, 4-3 | `CQRS`: команды и запросы, `data product` как реплика для чтения | ch04-cqrs.png | redrawn (4-2 и 4-3 в одной схеме) |
| 4 | 4-4 | Data Vault и звезда | — | skipped: сравнение схем, в тексте хватает одного абзаца |
| 4 | 4-5, 4-7 | Архитектура `data product` и пример с Bronze/Silver/Gold | ch04-platform.png | redrawn (одна схема на оба рисунка) |
| 4 | 4-6 | Снимки и `SCD` | ch04-historization.png | redrawn (свои три подхода) |
| 5 | Figure 5-1 | Понятия создания и использования API | — | skipped: покрыто текстом и ch05-api-landscape |
| 5 | Figure 5-2 | Хореография: сервисы без центра | ch05-orchestration-choreography | redrawn (вместе с оркестрацией) |
| 5 | Figure 5-3 | Слои сервисов снижают прозрачность | — | skipped: лимит 4 диаграммы, идея в тексте |
| 5 | Figure 5-4 | Составной API: логика у потребителя | ch05-composite-api | redrawn |
| 5 | Figure 5-5 | API gateway, ESB, service mesh | ch05-api-landscape | redrawn |
| 5 | Figure 5-6 | Пример архитектуры доменов A-F | — | skipped: пересказан таблицей |
| 5 | (наша) | CQRS: маршрутизация в gateway | ch05-cqrs-routing | redrawn (описано в тексте книги) |
| 6 | Figure 6-1 | Шаблоны доставки событий | — | skipped: разобрано в тексте, схема только перечисляет виды брокеров |
| 6 | Figure 6-2 | CEP как часть ESP | — | skipped: одна фраза в тексте |
| 6 | Figure 6-3 | Эталонная архитектура: producers, брокеры, функции, consumers | ch06-eda-reference.png | redrawn |
| 6 | Figure 6-4, 6-5, 6-6 | Добавляем data product, event store, streaming analytics | ch06-eda-extended.png | redrawn (три рисунка в одном) |
| 6 | Example 6-1, 6-2 | Событие с состоянием и уведомление | ch06-notification-vs-state.png | redrawn (наша схема) |
| 6 | (нет) | Внутренние и бизнес-потоки | ch06-stream-segregation.png | redrawn (наша схема) |
| 7 | 7-1 | Одна внутренняя архитектура приложения даёт и data products, и API | — | skipped: идея передана одним абзацем текста |
| 7 | 7-2 | Тактический blueprint: паттерны данных и интеграции | ch07-patterns-map.png | redrawn (вместе с 7-3 и 7-4) |
| 7 | 7-3 | Паттерны распространения данных | ch07-patterns-map.png | redrawn (в общей схеме) |
| 7 | 7-4 | Паттерны интеграции приложений | ch07-patterns-map.png | redrawn (в общей схеме) |
| 7 | 7-5 | Концептуальные, логические и физические модели у provider и consumer | ch07-model-linkage.png | redrawn |
| 7 | 7-6 | Пример решения: границы доменов | ch07-domain-boundaries.png | redrawn |
| 7 | 7-7 | Операционная модель: доменные команды, платформа, инфраструктура | ch07-operating-model.png | redrawn (вместе с 7-8) |
| 7 | 7-8 | Team Topologies для платформы данных | ch07-operating-model.png | redrawn (в общей схеме) |
| 8 | 8-1 | Рамка governance: домены с ролями и центральная команда | ch08-governance-framework.png | redrawn |
| 8 | 8-2 | Пример рамки одного клиента автора (роли по этапам жизненного цикла) | — | skipped: пример-таблица, идея в тексте про рамку |
| 8 | 8-3 | RBAC: пользователь, роль, права | — | skipped: простая связь, сравнение моделей дано таблицей в тексте |
| 8 | 8-4 | ACL: таблица прав на объект | — | skipped: то же, что 8-3 |
| 8 | 8-5 | ABAC и четыре компонента PEP, PDP, PIP, PAP | ch08-abac.png | redrawn |
| 8 | 8-6, 8-7 | Компоненты безопасности над архитектурой `data product` | ch08-security-architecture.png | redrawn (одна схема из двух) |
| 8 | 8-8 | Два способа сделать общее владение: разделить `data product` или встроить метаданные | — | skipped: лимит 4 схем, идея описана текстом |
| 8 | 8-9 | Поток авторизации API | ch08-api-security.png | redrawn |
| 9 | 9-1 | Метамодель в Microsoft Purview | ch09-metamodel.png | redrawn (вместе с 9-2, 9-3) |
| 9 | 9-2 | Экземпляр «customer dataset» и его связи | ch09-metamodel.png | redrawn |
| 9 | 9-3 | Метамодель для data product | ch09-metamodel.png | redrawn |
| 9 | 9-4 | Слои Graphmart в Anzo, ядро и расширения доменов | ch09-graph-layers.png | redrawn |
| 9 | 9-5 | Дизайн metalake и data marketplace | ch09-metalake-design.png | redrawn |
| 9 | 9-6 | Карта business capability со зрелостью | — | skipped: пример дашборда, идея описана текстом |
| 9 | 9-7 | Отчёт о здоровье домена | — | skipped: пример дашборда, идея описана текстом |
| 9 | наша | Три уровня моделей данных и источники метаданных | ch09-model-levels.png | redrawn (наша схема, в книге нет) |
| 10 | 10-1 | Четыре стиля MDM по Gartner | ch10-mdm-styles.png | redrawn |
| 10 | 10-2 | Мастеринг и раздача данных через MDM, master ID | ch10-master-id.png | redrawn |
| 10 | 10-3 | MDM внутри домена (данные домена) | ch10-scopes.png | redrawn: как три уровня охвата (enterprise, domain, local), потому что на уровнях держится вся идея |
| 10 | 10-4 | Четыре схемы сотрудничества доменов | — | skipped: показано таблицей в тексте |
| 10 | — | Место MDM между Silver и Gold (нашей схемы в книге нет) | ch10-lakehouse.png | new |
| 11 | Figure 11-1 | Провайдеры и потребители, децентрализованное взаимодействие | ch11-consumption-paths.png | redrawn (вместе с 11-2, 11-3: путь потребителя и цепочка consumer-provider) |
| 11 | Figure 11-2 | Domain data stores | ch11-consumption-paths.png | redrawn (объединён с 11-1) |
| 11 | Figure 11-3 | Consumer становится provider, цепочка | ch11-consumption-paths.png | redrawn (объединён с 11-1) |
| 11 | Figure 11-4 | DDS и data product вместе или раздельно | ch11-dds-blueprints.png | redrawn |
| 11 | Figure 11-5 | MLOps-процесс от начала до конца | ch11-mlops-lifecycle.png | redrawn |
| 11 | (нет в книге) | Self-service и managed данные | ch11-self-service-managed.png | redrawn (наша схема) |
| 12 | (наш) | Три фазы пути и роль центральной команды | ch12-phases.png | redrawn (обобщает 12-2, 12-3, 12-4) |
| 12 | 12-1 | Первая lakehouse-архитектура для одного домена | ch12-first-lakehouse.png | redrawn |
| 12 | 12-2 | Обновлённая lakehouse: real-time, metadata-driven framework, logging DB, виртуализация | — | skipped: описана текстом и таблицей фаз |
| 12 | 12-3 | Мультидоменная архитектура с observability, quality, transformation, automation | — | skipped: описана текстом |
| 12 | 12-4 | Архитектура на этапе оптимизации | — | skipped: описана текстом |
| 12 | 12-5 | Органы управления и доменные команды | — | skipped: описана текстом |
| 12 | 12-6 | DataOps: pipeline из восьми шагов | ch12-dataops-pipeline.png | redrawn |
| 12 | 12-7 | CI/CD: путь от development к production | ch12-cicd-branches.png | redrawn |
