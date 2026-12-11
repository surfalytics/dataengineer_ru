#!/usr/bin/env bash
# Разворачивает API оценок книг в Yandex Cloud. Можно запускать повторно: что уже есть, обновится.
#
#   bash scripts/book-votes/deploy.sh
#
# Что создаёт (имя у всех book-votes, каталог — текущий в yc):
#   сервисный аккаунт  роль ydb.editor на базу, functions.functionInvoker на функцию
#   YDB Serverless     до 1 ГБ и не больше 10 RU/s: так атака не съест много денег
#   Cloud Function     Node.js 22, 128 МБ; код из api/ собран в один index.js
#   API Gateway        /challenge, /vote, /stats; журнал запросов выключен (в нём были бы IP читателей)
#
# Нужно: yc с выполненным входом, node 22, jq, zip, openssl.
# Секрет VOTES_SECRET лежит в .env (если его нет, скрипт создаст). Скрипт не печатает секрет и токены.
set -euo pipefail

cd "$(dirname "$0")/../.."
NAME=book-votes
SITE=https://dataengineer.ru
API_DIR=scripts/book-votes/api

for tool in yc node jq zip openssl; do
  command -v "$tool" >/dev/null || { echo "Нужна программа: $tool" >&2; exit 1; }
done
echo "Каталог Yandex Cloud: $(yc config get folder-id)"

# 1. Секрет: подпись задач proof-of-work и хеши IP. Если его сменить, обнулятся лимиты.
touch .env
if ! grep -q '^VOTES_SECRET=' .env; then
  printf '\n# Секрет API оценок книг (scripts/book-votes/deploy.sh). Не меняйте без нужды.\nVOTES_SECRET=%s\n' "$(openssl rand -hex 32)" >>.env
  echo "VOTES_SECRET: создан и сохранён в .env"
fi
VOTES_SECRET=$(grep '^VOTES_SECRET=' .env | tail -1 | cut -d= -f2-)

# 2. Сервисный аккаунт функции.
SA_ID=$(yc iam service-account get --name "$NAME" --format json 2>/dev/null | jq -r '.id // empty' || true)
if [ -z "$SA_ID" ]; then
  SA_ID=$(yc iam service-account create --name "$NAME" --description "API оценок книг dataengineer.ru" --format json | jq -r .id)
fi
echo "Сервисный аккаунт: $SA_ID"

# Даёт роль сервисному аккаунту, если её ещё нет. $1 $2: группа команд yc, $3: id ресурса, $4: роль.
grant() {
  if ! yc "$1" "$2" list-access-bindings --id "$3" --format json |
    jq -e --arg r "$4" --arg s "$SA_ID" 'any(.[]?; .role_id == $r and .subject.id == $s)' >/dev/null; then
    yc "$1" "$2" add-access-binding --id "$3" --role "$4" --service-account-id "$SA_ID" >/dev/null
    echo "Роль $4: выдана"
  fi
}

# 3. База YDB Serverless.
if ! yc ydb database get --name "$NAME" >/dev/null 2>&1; then
  echo "YDB: создаём базу (1–3 минуты)…"
  yc ydb database create --name "$NAME" --serverless --sls-storage-size 1GB \
    --sls-enable-throttling-rcu=true --sls-throttling-rcu 10 \
    --description "Оценки книг dataengineer.ru" >/dev/null
fi
for _ in $(seq 60); do
  [ "$(yc ydb database get --name "$NAME" --format json | jq -r .status)" = RUNNING ] && break
  sleep 5
done
DB_JSON=$(yc ydb database get --name "$NAME" --format json)
[ "$(jq -r .status <<<"$DB_JSON")" = RUNNING ] || { echo "YDB: база не запустилась" >&2; exit 1; }
# Адрес в виде grpcs://host:2135/ru-central1/... (без ?database=, чтобы не ломать --environment).
YDB_CS=$(jq -r .endpoint <<<"$DB_JSON" | sed 's|/?database=/|/|')
echo "YDB: $YDB_CS"
grant ydb database "$(jq -r .id <<<"$DB_JSON")" ydb.editor

echo "YDB: таблицы…"
YDB_CONNECTION_STRING="$YDB_CS" YDB_ACCESS_TOKEN_CREDENTIALS="$(yc iam create-token)" node scripts/book-votes/ydb-schema.mjs

# 4. Функция: собираем api/index.mjs с зависимостями в один файл.
echo "Функция: сборка…"
npm ci --prefix "$API_DIR" --no-audit --no-fund --silent
BUILD=$(mktemp -d)
trap 'rm -rf "$BUILD"' EXIT
"$API_DIR/node_modules/.bin/esbuild" "$API_DIR/index.mjs" --bundle --platform=node --target=node22 \
  --format=cjs --outfile="$BUILD/index.js" --legal-comments=none --log-level=warning
(cd "$BUILD" && zip -q -9 fn.zip index.js)

FN_ID=$(yc serverless function get --name "$NAME" --format json 2>/dev/null | jq -r '.id // empty' || true)
if [ -z "$FN_ID" ]; then
  FN_ID=$(yc serverless function create --name "$NAME" --description "API оценок книг dataengineer.ru" --format json | jq -r .id)
fi
echo "Функция: новая версия…"
# Вывод yc содержит переменные окружения (там секрет), поэтому печатаем только id и статус.
yc serverless function version create --function-id "$FN_ID" \
  --runtime nodejs22 --entrypoint index.handler --memory 128m --execution-timeout 10s --concurrency 4 \
  --service-account-id "$SA_ID" --source-path "$BUILD/fn.zip" \
  --environment "YDB_CONNECTION_STRING=$YDB_CS,YDB_METADATA_CREDENTIALS=1,VOTES_SECRET=$VOTES_SECRET,ALLOWED_ORIGINS=$SITE,BOOKS_URL=$SITE/books.json" \
  --format json | jq -r '"Функция: версия \(.id), \(.status)"'
grant serverless function "$FN_ID" functions.functionInvoker
# Не больше 2 экземпляров функции в каждой зоне: потолок нагрузки на YDB и расходов.
yc serverless function set-scaling-policy --id "$FN_ID" --tag '$latest' \
  --zone-instances-limit 2 --zone-requests-limit 8 >/dev/null

# 5. API Gateway.
sed -e "s/__FUNCTION_ID__/$FN_ID/g" -e "s/__SA_ID__/$SA_ID/g" scripts/book-votes/gateway.yaml >"$BUILD/gateway.yaml"
GW_ID=$(yc serverless api-gateway get --name "$NAME" --format json 2>/dev/null | jq -r '.id // empty' || true)
if [ -z "$GW_ID" ]; then
  yc serverless api-gateway create --name "$NAME" --spec "$BUILD/gateway.yaml" --no-logging \
    --description "API оценок книг dataengineer.ru" >/dev/null
else
  yc serverless api-gateway update --id "$GW_ID" --spec "$BUILD/gateway.yaml" --no-logging >/dev/null
fi
API="https://$(yc serverless api-gateway get --name "$NAME" --format json | jq -r .domain)"

echo
echo "Готово. API: $API"
echo "Сводка: $(curl -s --max-time 15 "$API/stats")"
