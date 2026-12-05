"""Глава 11: HTTP-протокол Trino без клиентских библиотек (только стандартная библиотека)."""
import json
import urllib.request

BASE = "http://localhost:8086"
HEADERS = {"X-Trino-User": "demo"}


def call(url, data=None):
    req = urllib.request.Request(url, data=data, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)


reply = call(BASE + "/v1/statement", b"SELECT name, regionkey FROM tpch.tiny.nation WHERE regionkey = 3 ORDER BY name")
rows = []
while True:
    rows += reply.get("data", [])
    if "nextUri" not in reply:
        break
    reply = call(reply["nextUri"])
print(reply["stats"]["state"])
for row in rows:
    print(row)
