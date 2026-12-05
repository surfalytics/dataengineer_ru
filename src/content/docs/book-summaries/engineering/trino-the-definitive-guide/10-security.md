---
title: "Trino: The Definitive Guide, глава 10: Безопасность"
head:
  - tag: title
    content: "Безопасность Trino: LDAP, TLS, права и роли | Инжиниринг Данных"
description: "Конспект главы 10 Trino: The Definitive Guide на русском. Аутентификация, LDAP, права и роли, TLS и сертификаты, Kerberos, защита источников данных."
sidebar:
  order: 10
  label: "10. Безопасность"
tags:
  - books
  - trino
  - security
---

**Главная мысль:** по умолчанию Trino пускает всех и разрешает всё. Защита собирается из слоёв: проверка пользователя, права на данные, шифрование сети и ограничения в самих источниках.

## О чём глава

В [главе 5](/book-summaries/engineering/trino-the-definitive-guide/05-production-deployment/) вы развернули Trino для продакшена. Теперь его нужно закрыть. Глава отвечает: кого пускать, что разрешать и как защитить трафик.

Темы: аутентификация (пароль, LDAP, сертификат, Kerberos), авторизация, шифрование с `TLS`, защита источников данных и разделение `cluster`.

![Что защищает Trino: клиент, внутренний трафик, источники данных и права на данные](/assets/trino-the-definitive-guide/ch10-network-connections.png)

На схеме три сетевых соединения: клиент и `coordinator`, `coordinator` и `worker`, `worker` и источники данных (для каждого `catalog` своё). Каждое защищают отдельно. Четвёртый слой, права на сами данные, лежит поверх них.

## Аутентификация

Аутентификация — это проверка, кто пришёл. Trino поддерживает три основных способа: пароль, сертификат и Kerberos.

По умолчанию аутентификации нет. Любой, кто достучался до `coordinator`, может подключиться и выполнять запросы. Скрипт `ch10_users.py` показывает это на локальном Trino.

```python
"""Глава 10: без настройки аутентификации Trino верит любому имени пользователя."""
import trino

for name in ("alice", "bob", "admin"):
    conn = trino.dbapi.connect(host="localhost", port=8086, user=name)
    cur = conn.cursor()
    cur.execute("SELECT current_user")
    print(name, "->", cur.fetchone()[0])
```

```text
alice -> alice
bob -> bob
admin -> admin
```

После аутентификации идёт авторизация: она решает, что пользователю можно (см. ниже). У любой схемы аутентификации два общих требования:

- Трафик от клиента к `coordinator` идёт по `TLS`, то есть по HTTPS. Иначе пароль уйдёт открытым текстом.
- `Coordinator` и `worker` проверяют друг друга: во всех узлах в `config.properties` задают один секрет.

```properties
internal-communication.shared-secret=aLongRandomString
```

Секрет — длинная случайная строка, например из `openssl rand 512 | base64`.

### Пароль и LDAP

Пароль проверяет `password authenticator`: он берёт имя и пароль от клиента, проверяет их и создаёт `principal`. `Principal` — это учётная запись, под которой клиент прошёл проверку. Сейчас для проверки пароля Trino использует LDAP. Есть и простой `password file` с пользователями на `coordinator`, он годится для тестов.

LDAP (Lightweight Directory Access Protocol) — это протокол доступа к иерархическому каталогу учётных записей. Клиент отправляет имя и пароль на `coordinator`, тот проверяет их во внешнем LDAP-сервисе и создаёт `principal`.

![Клиент отправляет имя и пароль на coordinator, coordinator делает bind-запрос к LDAP-серверу](/assets/trino-the-definitive-guide/ch10-ldap-auth.png)

Нужны два файла. В `config.properties` на `coordinator`:

```properties
http-server.authentication.type=PASSWORD
```

И новый файл `etc/password-authenticator.properties`:

```properties
password-authenticator.name=ldap
ldap.url=ldaps://ldap-server:636
ldap.user-bind-pattern=${USER}@example.com
```

Этот шаблон подходит для Active Directory. Для других LDAP-серверов шаблон берёт идентификатор пользователя: `uid=${USER},OU=people,DC=example,DC=com`.

Из операций LDAP Trino использует `bind`: она подтверждает личность по имени и паролю. Trino подставляет имя в шаблон, и для `--user matt` получается `uid=matt,OU=people,DC=example,DC=com`.

> **Важно:** Trino требует защищённый LDAP (LDAPS). В `ldap.url` пишите `ldaps://`, а не `ldap://`. Если сертификат LDAP-сервера не из общеизвестного центра, добавьте его (или цепочку центра сертификации) в `truststore` на `coordinator`. К самому `coordinator` тоже нужен HTTPS.

Проверка из CLI: `trino --user matt --password`. Доступ можно ограничить группой: пусть входят `matt` и `maria`, а `jane` — нет. В `password-authenticator.properties` добавляют базу поиска и фильтр:

```properties
ldap.user-base-dn=OU=people,DC=example,DC=com
ldap.group-auth-pattern=(&(objectClass=inetOrgPerson)(uid=${USER})(memberof=CN=developers,OU=groups,DC=example,DC=com))
```

Пользователь должен состоять в группе `developers`. У `jane` пароль верный и `bind` проходит, но фильтр отбрасывает её.

### Другие типы аутентификации

Есть ещё Kerberos (старый способ, его часто ставят рядом с HDFS), `OAuth 2.0`, `JWT` и сертификаты. Сертификаты нужны в основном сервисам. Каждый тип живёт в отдельном плагине, а Starburst добавляет свои, например вход через Okta.

## Авторизация

Авторизация задаёт, что вошедший пользователь может делать. Она работает на двух уровнях: во всём Trino и внутри `catalog`.

### System access control

`System access control` решает, к каким `catalog` есть доступ и от чьего имени можно запускать запросы. Trino отделяет `principal`, под которым вы вошли, от пользователя запросов: несколько людей могут входить под общим `principal`, но работать от своего имени. По умолчанию любой `principal` может выступать как любой пользователь:

```bash
trino --krb5-principal alice@example.com --user bob
```

Так другой человек работает с правами `bob`, хотя ему их не выдавали. В боевой среде это нужно менять. Встроенных режимов три:

- `allow-all` — режим по умолчанию: любой вошедший делает всё.
- `read-only` — разрешены только чтение данных и метаданных (`SELECT`), без `CREATE`, `INSERT`, `DELETE`.
- `file` — правила в JSON-файле.

Режим `read-only` — самый быстрый способ снизить риск. Для анализа чтения хватает, поэтому можно поднять отдельный `cluster` только для чтения. Режим задают в `etc/access-control.properties` (`access-control.name=...`). Для `file` пишут:

```properties
access-control.name=file
security.config-file=etc/rules.json
```

В этом режиме любой `catalog` закрыт, пока правило явно его не разрешит. Правила проверяются по порядку, срабатывает первое подходящее. Исключение: `system` по умолчанию открыт всем. Пример из книги:

```json
{
  "catalogs": [
    {"user": "admin", "catalog": "system", "allow": true},
    {"catalog": "hive", "allow": true},
    {"user": "alice", "catalog": "postgresql", "allow": true},
    {"catalog": "system", "allow": false}
  ]
}
```

Здесь `admin` видит `system`, остальным его закрывает последнее правило. К `hive` доступ у всех, к `postgresql` — только у `alice`. Эти правила дают или закрывают доступ к `catalog` целиком. Права на отдельные таблицы так не задать.

> **Пояснение:** в книге в правилах стоит `"allow": true`. В Trino 484 пишут `"all"`, `"read-only"` или `"none"`. Скрипт `scripts/trino-code/ch10_access_control.sh` запускает второй контейнер с файлом `ch10_rules.json`: `admin` получает всё, `alice` читает `tpch` и пишет в `memory`, `bob` не подходит ни под одно правило.

```json
{
  "catalogs": [
    {"user": "admin", "catalog": ".*", "allow": "all"},
    {"user": "alice", "catalog": "tpch", "allow": "read-only"},
    {"user": "alice", "catalog": "memory", "allow": "all"}
  ]
}
```

Вывод скрипта:

```text
-- alice: SELECT count(*) AS nations FROM tpch.tiny.nation
 nations 
---------
      25 
(1 row)
-- alice: CREATE TABLE tpch.tiny.t1 (x int)
Query failed: Access Denied: Cannot create table tpch.tiny.t1

-- alice: CREATE TABLE memory.default.t1 AS SELECT * FROM tpch.tiny.nation
CREATE TABLE: 25 rows
-- bob: SELECT count(*) FROM tpch.tiny.nation
Query failed: Access Denied: Cannot access catalog tpch

-- bob: SHOW CATALOGS
 Catalog 
---------
 system  
(1 row)
-- admin: SHOW CATALOGS
 Catalog 
---------
 jmx     
 memory  
 system  
 tpcds   
 tpch    
(5 rows)
```

`alice` читает `tpch`, но не создаёт там таблицу. `bob` видит только `system`.

Чтобы пользователь не притворился другим, в правилах задают `principals`. Например, имя пользователя должно равняться имени из LDAP:

```json
{
  "catalogs": [{"allow": "all"}],
  "principals": [
    {"principal": "(.*)", "principal_to_user": "$1", "allow": "all"}
  ]
}
```

Регулярное выражение берёт `principal` целиком, а `$1` переносит захваченную часть в имя пользователя. Правило с `"principal": "group@example.com", "user": "alice|bob"` разрешает `alice` и `bob` работать и под общим `principal`.

### Connector access control

`Connector access control` задаёт права внутри `catalog`: на `schema`, таблицы и столбцы. Trino поддерживает стандартный `GRANT` на таблицы и представления (`view`) для пользователя или роли и часть прав стандарта SQL:

| Право | Что даёт |
|---|---|
| `SELECT` | чтение |
| `INSERT` | запись новых строк |
| `UPDATE` | изменение строк |
| `DELETE` | удаление строк |

Каждый `connector` реализует `ConnectorAccessControl` сам. Авторы пишут, что роли и `GRANT` работали только в `Hive connector`.

> **Пояснение:** в Trino 484 `GRANT` на `tpch` отвечает ошибкой `Catalog does not support permission management: tpch`. Роли в `memory` тоже нет: `Catalog 'memory' does not support role management`. Проверяйте, что поддерживает ваш `connector`.

Примеры из книги (таблица `datalake.ontime.flights`):

```sql
-- не запускается: нужен коннектор с правами (datalake)
GRANT SELECT ON datalake.ontime.flights TO matt;
GRANT SELECT, DELETE ON datalake.ontime.flights TO matt WITH GRANT OPTION;
```

`WITH GRANT OPTION` разрешает `matt` выдавать эти права другим. Выдавать право может тот, у кого оно есть с `GRANT OPTION`, или владелец таблицы. Владельца задают так: `ALTER SCHEMA ontime SET AUTHORIZATION matt;`.

`RBAC` (`role-based access control`) работает через роли. Роль — это набор прав, который назначают пользователям или другим ролям. Лучше выдавать права ролям, а людей добавлять в роли.

```sql
-- не запускается: нужен коннектор с ролями (datalake)
CREATE ROLE admin;
GRANT SELECT, DELETE ON datalake.ontime.flights TO admin;
GRANT admin TO USER matt, martin;
```

Права отбирают двумя способами: убрать пользователя из роли (`REVOKE admin FROM USER matt;`) или убрать право у роли (`REVOKE DELETE ON datalake.ontime.flights FROM admin;`), тогда оно пропадёт у всех участников. Пользователь может состоять в нескольких ролях, и права складываются. Чтобы работать с правами одной роли, используйте `SET ROLE developer;`. Вместо имени роли можно указать `ALL` (права всех ваших ролей) или `NONE` (ни одной роли).

## Шифрование

Шифрование делает данные нечитаемыми для всех, у кого нет ключа, так что перехват ничего не даёт. Trino шифрует данные в двух состояниях.

| Состояние | Где шифруется |
|---|---|
| В движении (`in transit`) | клиент и `coordinator`; `coordinator` и `worker`; источники данных (например S3) и `cluster` |
| В покое (`at rest`) | сами источники данных вне `cluster`; диск на узлах, куда пишет `spill to disk` |

Каждый вариант включают независимо, но не каждое сочетание разумно. Шифровать трафик внутри `cluster` и оставить открытым клиентский бессмысленно: данные запросов уязвимы. Минимум — шифровать клиентское соединение.

Все соединения Trino идут по HTTP. Поверх него кладут `TLS` (преемник `SSL`), и получается HTTPS. Старый `SSL` небезопасен, а когда говорят «SSL», обычно имеют в виду `TLS`.

### Как работает HTTPS

Сервер отправляет клиенту `TLS`-сертификат, и начинается `TLS handshake`. В нём стороны договариваются об алгоритмах, клиент проверяет сертификат, и обе стороны получают сеансовые ключи. Дальше данные шифруются этими ключами до конца сеанса.

![Клиент проверяет сертификат coordinator по truststore, а coordinator хранит приватный ключ в keystore](/assets/trino-the-definitive-guide/ch10-tls-keystore.png)

Слева `coordinator` с `keystore`, справа клиент с `truststore`: клиент сверяет сертификат сервера с тем, чему доверяет.

### Шифрование трафика клиента и coordinator

Причин две. С LDAP пароль идёт открытым текстом, а токен Kerberos (`SPNEGO`) можно перехватить, поэтому Trino требует `TLS`, когда включена любая аутентификация. К тому же результаты запросов идут открытым текстом.

Сертификат работает на паре ключей. Открытый ключ доступен всем, приватный хранит владелец, и расшифровать сообщение, зашифрованное открытым ключом, может только он. В сертификате лежат домен, владелец, открытый ключ и подпись: данные хешируют и шифруют приватным ключом.

Обычно сертификат подписывает центр сертификации (CA), например DigiCert или GlobalSign: он проверяет, что запрашивающий владеет доменом. Открытые ключи таких центров есть в ОС, браузерах и JVM. Клиент расшифровывает подпись открытым ключом и сравнивает с содержимым сертификата, чтобы убедиться, что его не подменили.

Чтобы включить HTTPS на `coordinator`, добавьте в `config.properties`:

| Свойство | Что делает |
|---|---|
| `http-server.https.enabled` | `true` включает HTTPS, по умолчанию `false` |
| `http-server.http.enabled` | `false` выключает HTTP, по умолчанию `true` |
| `http-server.https.keystore.path` | путь к `keystore` Java или к PEM-файлу с ключом и сертификатом |
| `http-server.https.keystore.key` | пароль к `keystore` |

> **Важно:** включение HTTPS не выключает HTTP. Пока настраиваете, держите HTTP включённым для отладки, потом отключите.

Минимальная конфигурация с общеизвестным сертификатом в формате PEM:

```properties
http-server.https.enabled=true
http-server.https.port=8443
http-server.https.keystore.path=etc/mytrinocluster.pem
```

После изменений перезапустите `coordinator`. Клиентам ничего настраивать не нужно: общеизвестный центр они уже знают. С Java `keystore` добавляют ещё `http-server.https.keystore.key`.

### Keystore и truststore

`Keystore` — это хранилище ключей и сертификатов X.509 (стандарт формата сертификата). `Truststore` технически такое же, но роль другая: `keystore` нужен, чтобы доказать свою личность, `truststore` — чтобы проверить чужую. Поэтому `coordinator` держит `keystore` с приватным ключом и подписанным сертификатом, а клиент — `truststore`. Если сертификат подписал CA, в `truststore` лежат корневой и промежуточные сертификаты CA, если нет — сам сертификат Trino.

Самоподписанный сертификат подписан собственным ключом. Он намного менее безопасен: его можно подделать в атаке `man-in-the-middle`. Используйте его, только если уверены в сети и машине.

### Создание keystore и truststore

Утилита `keytool` входит в любой JDK. Возьмём самоподписанный сертификат.

> **Предупреждение:** авторы настоятельно советуют взять общеизвестный сертификат и поставить его на балансировщик перед Trino или на сам Trino. Так не нужно управлять сертификатами.

Создаём `keystore` для `coordinator`:

```bash
keytool -genkeypair \
    -alias trino_server \
    -dname CN=*.example.com \
    -validity 10000 -keyalg RSA -keysize 2048 \
    -keystore keystore.jks \
    -keypass password \
    -storepass password
```

Файл `keystore.jks` указывают в `http-server.https.keystore.path`, пароль — в `http-server.https.keystore.key`. Сертификат `*.example.com` (wildcard) подходит всем узлам в этом домене. Минус в том, что им может воспользоваться и любой другой узел домена. Список сужают через `SubjectAltName`. Можно выпускать сертификат на каждый узел, но тогда новому узлу при росте `cluster` нужен свой.

Клиенту нужен `truststore`. Копировать на клиент весь `keystore` нельзя: в нём приватный ключ. Поэтому сертификат экспортируют и импортируют в новый `truststore`:

```bash
keytool -exportcert -alias trino_server -file trino_server.cer \
    -keystore keystore.jks -storepass password
keytool -importcert -alias trino_server -file trino_server.cer \
    -keystore truststore.jks -storepass password
```

`Keytool` спросит, доверять ли самоподписанному сертификату: введите `yes`. Готовый `truststore.jks` раздают клиентам. Подключение из CLI:

```bash
trino --server https://trino-coordinator.example.com:8443 \
      --truststore-path ~/truststore.jks \
      --truststore-password password
```

### Шифрование внутри cluster

Клиент часто идёт по недоверенной сети, а `cluster` обычно стоит в защищённой, поэтому шифрование внутри необязательно. Включайте его, если опасаетесь злоумышленника в сети `cluster`. Trino сам создаёт сертификаты на всех узлах: достаточно общего секрета и требования HTTPS на всех узлах.

```properties
internal-communication.shared-secret=aLongRandomString
internal-communication.https.required=true
http-server.https.enabled=true
http-server.https.port=8443
discovery.uri=https://coordinator.example.com:8443
```

Перезапустите `coordinator` и все `worker`.

> **Предупреждение:** когда всё заработает, отключите HTTP: `http-server.http.enabled=false`. Иначе пользователь всё равно подключится по HTTP.

## Центр сертификации и самоподписанные сертификаты

Самоподписанный сертификат проще для опытов, но организации часто его запрещают. Тогда сертификат подписывает CA. После создания `keystore` вы отправляете в CA запрос на подпись (`CSR`), получаете подписанный сертификат и импортируете его в `keystore`. 

В Java есть `truststore` по умолчанию, но нужного CA там может не оказаться, а у организации бывает свой внутренний CA. Поэтому и с CA авторы советуют отдельный `truststore` для Trino.

В него лучше положить цепочку сертификатов CA, а не сертификаты Trino. Цепочка — это список сертификатов, где каждый подписан следующим. Наверху корневой сертификат, он самоподписанный и подписывает промежуточные. Сертификат Trino подписан промежуточным. Так при перевыпуске сертификатов `truststore` не нужно править.

![Truststore клиента содержит корневой и промежуточный сертификаты CA, сертификат coordinator проверяется по этой цепочке](/assets/trino-the-definitive-guide/ch10-ca-chain.png)

Корневой CA подписывает промежуточный, тот подписывает сертификат `coordinator`. Импорт делается теми же командами `keytool -importcert`: сначала корневой сертификат, затем все промежуточные.

## Аутентификация сертификатом

В настройках выше сертификат предъявлял только сервер. При `mutual TLS` клиент тоже присылает сертификат, а сервер проверяет его по своему `truststore`. Способ часто используют сервисы и автоматические системы.

Полная конфигурация `coordinator` в `config.properties`:

```properties
http-server.http.enabled=false
http-server.https.enabled=true
http-server.https.port=8443
http-server.https.keystore.path=/etc/trino/trino_keystore.jks
http-server.https.keystore.key=slickpassword
http-server.https.truststore.path=/etc/trino/trino_truststore.jks
http-server.https.truststore.key=slickpassword
internal-communication.shared-secret=aLongRandomString
internal-communication.https.required=true
http-server.authentication.type=CERTIFICATE
```

Тип `CERTIFICATE` заставляет `coordinator` в `TLS handshake` запросить сертификат у клиента.

Подключение с `--user matt` даёт `Authentication failed: Unauthorized`: клиент не передал сертификат. Нужен собственный `keystore` клиента с его парой ключей, он создаётся тем же `keytool -genkeypair` с `-dname CN=matt` и добавляется в CLI флагами `--keystore-path` и `--keystore-password`.

Теперь аутентификация проходит, а авторизация нет: `Access Denied: Authenticated user ... cannot become user matt`. Trino берёт из сертификата `subject distinguished name`, то есть `CN=matt`, и считает его `principal`, а пользователь в CLI — `matt`. Решений два: передать `--user CN=matt` или настроить `file-based access control`:

```json
{
  "catalogs": [{"allow": "all"}],
  "principals": [
    {"principal": "CN=(.*)", "principal_to_user": "$1", "allow": "all"}
  ]
}
```

Регулярное выражение превращает `CN=matt` в `matt`. После перезапуска `coordinator` проходят и аутентификация, и авторизация.

## Kerberos

Kerberos — широко используемый протокол аутентификации, важный для `Hive connector`, потому что с HDFS и Hive его используют часто. Trino поддерживает его в двух ролях: клиенты входят в `coordinator` по Kerberos, а `Hive connector` входит в Hadoop `cluster` с Kerberos. `Principal` проверяется по паролю или по файлу `keytab`.

`Coordinator` должен видеть центр распределения ключей `KDC`: он проверяет `principal` и выдаёт сеансовые ключи (обычно порт 88). В MIT Kerberos нужна секция `[realms]` в `/etc/krb5.conf`.

Включение на `coordinator`:

```properties
http-server.authentication.type=KERBEROS
http-server.authentication.krb5.service-name=trino
http-server.authentication.krb5.keytab=/etc/trino/trino.keytab
```

Настройки `worker` менять не нужно. Клиенту нужны `keytab`, `principal` и `krb5.conf`, а затем параметры CLI или свойства `JDBC`. 

## Защита источников данных

Каждый `catalog` содержит строку подключения и учётные данные источника. Во многих `connector` Trino входит в источник как служебный пользователь, и любой запрос любого человека выполняется там от него. Отсюда простая защита: без прав на запись у служебного пользователя все пользователи Trino получают только чтение, а без доступа к `schema` или таблице Trino их не видит. Для тонкой настройки есть три приёма:

- создать несколько служебных пользователей с разными правами и несколько `catalog` с одним `connector` на тот же источник;
- использовать разные строки подключения: строка PostgreSQL содержит имя базы, так что один сервер делится на несколько `catalog`;
- ограничить столбцы и строки в самом источнике: закрыть исходные таблицы и открыть представления с нужным содержимым.

Крайний случай — отдельная база с нужными данными, которую заполняет `ETL`, в том числе сам Trino. Готовые `catalog` раздают пользователям через `system access control`. Скрипт `ch10_views.sql` показывает представление без телефона, адреса и баланса.

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch10;
DROP VIEW IF EXISTS memory.ch10.customer_safe;
-- В представление попали только безопасные столбцы. Телефон, адрес и баланс скрыты.
CREATE VIEW memory.ch10.customer_safe AS
SELECT custkey, name, nationkey, mktsegment
FROM tpch.tiny.customer;
SELECT * FROM memory.ch10.customer_safe ORDER BY custkey LIMIT 3;
SHOW COLUMNS FROM memory.ch10.customer_safe;
```

```text
CREATE SCHEMA
DROP VIEW
CREATE VIEW
 custkey |        name        | nationkey | mktsegment 
---------+--------------------+-----------+------------
       1 | Customer#000000001 |        15 | BUILDING   
       2 | Customer#000000002 |        13 | AUTOMOBILE 
       3 | Customer#000000003 |         1 | AUTOMOBILE 
(3 rows)
   Column   |    Type     | Extra | Comment 
------------+-------------+-------+---------
 custkey    | bigint      |       |         
 name       | varchar(25) |       |         
 nationkey  | bigint      |       |         
 mktsegment | varchar(10) |       |         
(4 rows)
```

Новая возможность — `impersonation`: учётные данные пользователя доходят до источника, и права в Trino повторяют права в базе. Она есть не во всех `connector`.

## Kerberos и Hive connector

По умолчанию `Hive connector` работает без аутентификации, но умеет Kerberos: его настраивают для `Hive Metastore` (`HMS`) и HDFS. Если `krb5.conf` лежит не в `/etc/krb5.conf`, путь задают в `jvm.config` свойством `-Djava.security.krb5.conf`. К `HMS` Trino подключается через `SASL`. Включение в свойствах `catalog`:

```properties
hive.metastore.authentication.type=KERBEROS
hive.metastore.service.principal=hive/hive-metastore-host.example.com@EXAMPLE.COM
hive.metastore.client.principal=trino@EXAMPLE.COM
hive.metastore.client.keytab=/etc/trino/hive.keytab
```

Trino входит как `principal` из `hive.metastore.client.principal` по `keytab` и сверяет личность `HMS` с `hive.metastore.service.principal`. Файл `keytab` нужно разложить на все узлы.

> **Предупреждение:** у client principal должны быть права удалять файлы в `hive/warehouse`. Иначе при `DROP` удалятся только метаданные, а данные останутся на диске, ведь данные внутренних таблиц удаляет сам `HMS`. Ошибки удаления при этом молча игнорируются.

Для HDFS так же:

```properties
hive.hdfs.authentication.type=KERBEROS
hive.hdfs.trino.principal=hdfs@EXAMPLE.COM
hive.hdfs.trino.keytab=/etc/trino/hdfs.keytab
```

> **Пояснение:** в новых версиях Trino для работы с HDFS в `catalog` нужно также включить поддержку: `fs.hadoop.enabled=true`. Проверьте документацию своей версии.

## Разделение cluster

Ещё один крупный приём — развести источники и `catalog` по разным `cluster`. Он нужен в двух случаях:

- нужно отделить чтение от `ETL` и других операций записи;
- данные лежат на разной инфраструктуре из-за требований закона, например веб-трафик отдельно от медицинских, финансовых и персональных данных.

Так каждый `cluster` настраивают под своё применение и ставят ближе к данным. Это выигрыш в скорости и цене.

## Итоги главы

- По умолчанию в Trino нет аутентификации и разрешено всё, поэтому для продакшена безопасность нужно настраивать явно.
- Аутентификация бывает по паролю (LDAP), сертификату и Kerberos; для любого типа нужен HTTPS и общий секрет `internal-communication.shared-secret`.
- Trino требует защищённый LDAP (`ldaps://`); группы LDAP ограничивают, кто входит.
- `System access control` работает на уровне `catalog` (`allow-all`, `read-only`, `file`), а `connector access control` даёт `GRANT` и роли внутри `catalog`, если `connector` это поддерживает.
- Правила `principals` связывают имя при входе и имя пользователя запросов, иначе пользователь может выдать себя за другого.
- Шифрование строят на `TLS`: `keystore` нужен, чтобы доказать себя, `truststore` — чтобы проверить других. Лучше брать сертификат общеизвестного CA, чем самоподписанный.
- После настройки HTTPS нужно отключить HTTP: `http-server.http.enabled=false`.
- `Mutual TLS` проверяет сертификат клиента, а `CN` из него становится `principal`.
- В источниках защиту дают служебные пользователи, отдельные `catalog` и представления над таблицами.
- Kerberos с `Hive connector` настраивают отдельно для `HMS` и HDFS. Данные с разными требованиями можно разнести по разным `cluster`.

## Ключевые термины

| Термин | Значение |
|---|---|
| аутентификация | проверка, кто пришёл |
| авторизация | проверка, что пользователю можно |
| `principal` | учётная запись, под которой клиент прошёл аутентификацию |
| LDAP | протокол доступа к каталогу учётных записей; Trino использует операцию `bind` |
| `system access control` | правила на уровне всего Trino, по `catalog` и `principal` |
| `connector access control` | права `GRANT` на таблицы и представления внутри `catalog` |
| `file-based access control` | правила доступа в JSON-файле |
| `RBAC` | права выдают ролям, роли выдают людям |
| `TLS` | протокол шифрования сетевого трафика; HTTP поверх него даёт HTTPS |
| `keystore` | хранилище ключей и сертификатов, чтобы доказать свою личность |
| `truststore` | хранилище сертификатов, чтобы проверять чужую личность |
| `mutual TLS` | обе стороны предъявляют сертификаты |
| `impersonation` | запрос к источнику от имени конечного пользователя |

## Что это значит на практике

- Без настроенной аутентификации Trino открыт любому, кто видит порт.
- Для общего аналитического доступа поднимите `cluster` в режиме `read-only`.
- Берите сертификат общеизвестного CA и ставьте его на балансировщик: так не нужно управлять `keystore` и `truststore`.
- После настройки HTTPS выключайте HTTP и добавляйте правила `principals`.
- Не полагайтесь на один слой: сочетайте права в Trino, служебных пользователей и представления над чувствительными таблицами.
- Роли и `GRANT` зависят от `connector`: проверьте свой до проектирования модели доступа.

## Практика в Trino

Нужен Docker и локальный Trino 484 (`scripts/trino-code/trino-up`). Запускайте блоки командой `scripts/trino-code/trino-sql < файл.sql`. Мы построим безопасные представления над таблицей клиентов.

### Шаг 1. Создаём таблицу

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch10;
DROP TABLE IF EXISTS memory.ch10.customers;
CREATE TABLE memory.ch10.customers AS
SELECT c.custkey, c.name, c.phone, c.acctbal, c.mktsegment,
       n.name AS nation, r.name AS region
FROM tpch.tiny.customer AS c
JOIN tpch.tiny.nation AS n ON c.nationkey = n.nationkey
JOIN tpch.tiny.region AS r ON n.regionkey = r.regionkey;
SELECT count(*) AS customers, count(DISTINCT region) AS regions FROM memory.ch10.customers;
```

```text
CREATE SCHEMA
DROP TABLE
CREATE TABLE: 1500 rows
 customers | regions 
-----------+---------
      1500 |       5 
(1 row)
```

### Задания

**Задание 1.** Создайте представление `customers_europe` только для `region = 'EUROPE'` и без столбцов `phone` и `acctbal`. Посчитайте клиентов по странам.

<details><summary>Решение</summary>

```sql
DROP VIEW IF EXISTS memory.ch10.customers_europe;
CREATE VIEW memory.ch10.customers_europe AS
SELECT custkey, name, mktsegment, nation
FROM memory.ch10.customers
WHERE region = 'EUROPE';
SELECT nation, count(*) AS customers
FROM memory.ch10.customers_europe
GROUP BY nation
ORDER BY nation;
```

```text
DROP VIEW
CREATE VIEW
     nation     | customers 
----------------+-----------
 FRANCE         |        36 
 GERMANY        |        57 
 ROMANIA        |        64 
 RUSSIA         |        59 
 UNITED KINGDOM |        56 
(5 rows)
```

Представление работает как `row filter`: видны только европейские клиенты.

</details>

**Задание 2.** Создайте представление `customers_masked`: оставьте в телефоне только код страны (первые два символа) и добавьте `-***`.

<details><summary>Решение</summary>

```sql
DROP VIEW IF EXISTS memory.ch10.customers_masked;
CREATE VIEW memory.ch10.customers_masked AS
SELECT custkey, name,
       concat(substr(phone, 1, 2), '-***') AS phone,
       mktsegment
FROM memory.ch10.customers;
SELECT * FROM memory.ch10.customers_masked ORDER BY custkey LIMIT 3;
```

```text
DROP VIEW
CREATE VIEW
 custkey |        name        | phone  | mktsegment 
---------+--------------------+--------+------------
       1 | Customer#000000001 | 25-*** | BUILDING   
       2 | Customer#000000002 | 23-*** | AUTOMOBILE 
       3 | Customer#000000003 | 11-*** | AUTOMOBILE 
(3 rows)
```

Это `column mask`: столбец есть, настоящих значений нет.

</details>

**Задание 3.** Создайте представление `segment_stats` с числом клиентов по `region` и `mktsegment`. Оставьте только группы не меньше 50 клиентов: так малые группы не раскрывают отдельных людей. Сколько групп осталось?

<details><summary>Решение</summary>

```sql
DROP VIEW IF EXISTS memory.ch10.segment_stats;
CREATE VIEW memory.ch10.segment_stats AS
SELECT region, mktsegment, count(*) AS customers
FROM memory.ch10.customers
GROUP BY region, mktsegment
HAVING count(*) >= 50;
SELECT * FROM memory.ch10.segment_stats ORDER BY customers DESC, region, mktsegment LIMIT 5;
SELECT count(*) AS visible_groups FROM memory.ch10.segment_stats;
```

```text
DROP VIEW
CREATE VIEW
   region    | mktsegment | customers 
-------------+------------+-----------
 AFRICA      | BUILDING   |        85 
 AMERICA     | BUILDING   |        72 
 ASIA        | AUTOMOBILE |        72 
 MIDDLE EAST | HOUSEHOLD  |        68 
 MIDDLE EAST | BUILDING   |        67 
(5 rows)
 visible_groups 
----------------
             23 
(1 row)
```

Осталось 23 группы из 25. Представление отдаёт агрегаты, а не строки клиентов.

</details>

## Вопросы для самопроверки

1. Почему аутентификация и авторизация — разные шаги? Приведите пример из главы, где первая проходит, а вторая нет.
2. Почему Trino требует HTTPS, когда включена аутентификация по паролю или Kerberos?
3. Чем `keystore` отличается от `truststore` и почему на клиент нельзя копировать `keystore` с `coordinator`?
4. Какой риск несёт режим по умолчанию, при котором любой `principal` может выступать как любой пользователь, и как это закрыть?
5. Когда лучше разделить данные на несколько `cluster`, а когда хватит служебных пользователей и представлений?
6. Что нужно сделать после включения HTTPS и почему?

Предыдущая: [Продвинутый SQL](/book-summaries/engineering/trino-the-definitive-guide/09-advanced-sql/). Следующая: [Интеграция Trino с другими инструментами](/book-summaries/engineering/trino-the-definitive-guide/11-integrations/).
