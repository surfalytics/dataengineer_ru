#!/usr/bin/env bash
# Глава 10: file-based system access control в отдельном контейнере Trino 484 (порт 8087).
# Основной контейнер trino-tdg не трогаем. Правила: ch10_rules.json.
set -uo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
NAME=trino-ch10
IMAGE="${TRINO_IMAGE:-trinodb/trino:484}"
docker rm -f "$NAME" >/dev/null 2>&1 || true
printf 'access-control.name=file\nsecurity.config-file=/etc/trino/rules.json\n' > "$DIR/.ch10_access-control.properties"
docker run -d --name "$NAME" -p 8087:8080 \
  -v "$DIR/.ch10_access-control.properties:/etc/trino/access-control.properties:ro" \
  -v "$DIR/ch10_rules.json:/etc/trino/rules.json:ro" "$IMAGE" >/dev/null
for _ in $(seq 1 90); do
  docker exec "$NAME" trino --execute "SELECT 1" >/dev/null 2>&1 && break
  sleep 2
done
run() { # run <user> <sql>
  echo "-- $1: $2"
  docker exec "$NAME" trino --user "$1" --output-format=ALIGNED --progress=false --execute "$2" 2>&1 | sed -E 's/^Query [0-9a-z_]+ failed/Query failed/'
}
run alice "SELECT count(*) AS nations FROM tpch.tiny.nation"
run alice "CREATE TABLE tpch.tiny.t1 (x int)"
run alice "CREATE TABLE memory.default.t1 AS SELECT * FROM tpch.tiny.nation"
run bob "SELECT count(*) FROM tpch.tiny.nation"
run bob "SHOW CATALOGS"
run admin "SHOW CATALOGS"
docker rm -f "$NAME" >/dev/null
rm -f "$DIR/.ch10_access-control.properties"
