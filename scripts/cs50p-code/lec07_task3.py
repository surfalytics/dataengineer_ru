# Практика 3: разбор строк журнала загрузки.
import re

LOG = """\
2026-11-30 02:00:01 INFO load_orders started
2026-11-30 02:03:12 ERROR load_orders timeout after 180s
2026-11-30 02:03:20 INFO load_users started
broken line without a date
2026-11-30 02:05:44 ERROR load_users duplicate key 42
2026-11-30 02:06:00 WARNING load_events slow batch"""

PATTERN = r"^(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}:\d{2}) (INFO|WARNING|ERROR) (\w+) (.+)$"

errors = []
skipped = 0
for line in LOG.splitlines():
    if m := re.search(PATTERN, line):
        date, time, level, job, message = m.groups()
        if level == "ERROR":
            errors.append((time, job, message))
    else:
        skipped += 1

for time, job, message in errors:
    print(f"{time}  {job:<12}{message}")
print(f"ошибок: {len(errors)}, строк не разобрано: {skipped}")
