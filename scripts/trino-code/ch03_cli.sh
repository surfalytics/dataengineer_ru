#!/usr/bin/env bash
# Глава 3: CLI в режиме --execute и разные форматы вывода (CLI внутри контейнера trino-tdg).
set -u
"$(dirname "$0")/trino-up"
T="docker exec -i trino-tdg trino --progress=false"
Q='SELECT nationkey, name, regionkey FROM tpch.tiny.nation ORDER BY nationkey LIMIT 3'
echo "--- version"; $T --version
echo "--- CSV (по умолчанию в --execute)"; $T --execute "$Q" 2>&1
echo "--- CSV_HEADER"; $T --output-format=CSV_HEADER --execute "$Q" 2>&1
echo "--- JSON"; $T --output-format=JSON --execute "$Q" 2>&1
echo "--- VERTICAL"; $T --output-format=VERTICAL --execute "$Q" 2>&1
echo "--- catalog и schema"; $T --catalog tpch --schema tiny --execute 'SELECT count(*) FROM nation' 2>&1
