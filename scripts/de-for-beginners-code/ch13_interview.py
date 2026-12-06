"""Глава 13: типичные задачи coding interview и retry с backoff."""
import csv
import io
from collections import Counter, defaultdict

# 1. Дубликаты в списке (порядок первого появления сохраняем)
ids = ["a17", "b02", "a17", "c33", "b02", "a17"]
counts = Counter(ids)
duplicates = [x for x in dict.fromkeys(ids) if counts[x] > 1]
print("дубликаты:", duplicates)

# 2. Группируем записи лога по IP
log = [
    "203.0.113.5 GET /home",
    "198.51.100.7 GET /cart",
    "203.0.113.5 POST /login",
    "203.0.113.5 GET /cart",
]
by_ip = defaultdict(list)
for line in log:
    ip, method, path = line.split()
    by_ip[ip].append(f"{method} {path}")
for ip in sorted(by_ip):
    print(ip, "->", by_ip[ip])

top_ip, hits = Counter(l.split()[0] for l in log).most_common(1)[0]
print("самый частый IP:", top_ip, hits)

# 3. Самый частый пользователь в CSV
raw = "user,page\nanna,/home\nboris,/cart\nanna,/cart\nanna,/pay\nboris,/home\n"
rows = csv.DictReader(io.StringIO(raw))
top_user, top_hits = Counter(r["user"] for r in rows).most_common(1)[0]
print("самый частый:", top_user, top_hits)


# 4. Retry с экспоненциальным backoff (паузу только считаем, не ждём)
def with_retry(func, attempts=4, base_delay=1, sleep=lambda s: None):
    for attempt in range(1, attempts + 1):
        try:
            return func()
        except ConnectionError as err:
            if attempt == attempts:
                raise
            delay = base_delay * 2 ** (attempt - 1)
            print(f"попытка {attempt} не удалась ({err}), ждём {delay} с")
            sleep(delay)


calls = {"n": 0}


def flaky_api():
    calls["n"] += 1
    if calls["n"] < 3:
        raise ConnectionError("timeout")
    return "данные получены"


print(with_retry(flaky_api))
