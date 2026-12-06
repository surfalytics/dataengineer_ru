"""Глава 15: пересчёт (restatement) или новый релиз (release set) и кого уведомить."""
from datetime import date

WINDOW_CLOSES = date(2024, 4, 5)  # после этой даты пересчёты прошлого периода закрыты
LIMIT = 0.04                      # допустимое отклонение между релизами: 4%

# lineage: какая таблица кормит какие
LINEAGE = {
    "raw_orders": ["fct_revenue"],
    "fct_revenue": ["report_monthly", "dash_sales"],
    "report_monthly": [],
    "dash_sales": [],
}
OWNERS = {"report_monthly": "финансы", "dash_sales": "продажи"}


def downstream(table):
    """Все таблицы ниже по потоку, в порядке обхода."""
    seen, queue = [], list(LINEAGE[table])
    while queue:
        t = queue.pop(0)
        if t not in seen:
            seen.append(t)
            queue.extend(LINEAGE[t])
    return seen


def classify(old, new, today):
    change = (new - old) / old
    if today <= WINDOW_CLOSES:
        return change, "restatement: окно открыто, пересчитываем и уведомляем"
    if abs(change) <= LIMIT:
        return change, "release set: в норме, войдёт в следующий релиз"
    return change, "release set: больше 4%, сначала разбор причины"


for today, old, new in [
    (date(2024, 4, 3), 11600.0, 11700.0),
    (date(2024, 4, 9), 11600.0, 11700.0),
    (date(2024, 4, 9), 8100.0, 8800.0),
]:
    change, verdict = classify(old, new, today)
    print(f"{today} {change:+.1%} -> {verdict}")

hit = downstream("fct_revenue")
print("затронуты:", hit)
print("уведомить:", sorted({OWNERS[t] for t in hit if t in OWNERS}))
