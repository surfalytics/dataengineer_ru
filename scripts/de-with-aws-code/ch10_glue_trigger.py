"""Глава 10: triggering criteria в Glue workflow: 100 событий или 3600 секунд."""
BATCH, WINDOW = 100, 3600  # событий и секунд с первого необработанного события


def at(h, m):
    return h * 3600 + m * 60


def hhmm(sec):
    return f"{sec // 3600}:{sec % 3600 // 60:02d}"


events = [at(8, 0) + round(i * 2400 / 99) for i in range(100)]    # 8:00-8:40
events += [at(8, 41) + round(i * 3000 / 74) for i in range(75)]   # 8:41-9:31


def runs(events):
    pending, deadline = [], None
    for t in events:
        if pending and t >= deadline:  # время ожидания вышло раньше этого события
            yield deadline, len(pending), "прошёл час"
            pending = []
        if not pending:
            deadline = t + WINDOW
        pending.append(t)
        if len(pending) == BATCH:
            yield t, BATCH, "набралось 100 событий"
            pending = []
    if pending:
        yield deadline, len(pending), "прошёл час"


for n, (when, count, why) in enumerate(runs(events), 1):
    print(f"запуск {n}: {hhmm(when)}, событий {count}, причина: {why}")
