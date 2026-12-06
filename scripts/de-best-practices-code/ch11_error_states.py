"""Глава 11: fail-fast против конечного автомата, и проектирование по контракту (DbC)."""

FAILS = {2, 3}  # на этих партиях внешний сервис падает


def fail_fast(batches):
    done = []
    for b in batches:
        if b in FAILS:
            print(f"  партия {b}: ошибка, процесс остановлен")
            break
        done.append(b)
    return done


TRANSITIONS = {
    ("NORMAL", "ok"): "NORMAL",
    ("NORMAL", "error"): "DEGRADED",
    ("DEGRADED", "error"): "DEGRADED",
    ("DEGRADED", "ok"): "RECOVERING",
    ("RECOVERING", "ok"): "NORMAL",
    ("RECOVERING", "error"): "DEGRADED",
}


def state_machine(batches):
    state, backlog, done = "NORMAL", [], []
    for b in batches:
        event = "error" if b in FAILS else "ok"
        if event == "error":
            backlog.append(b)  # плавная деградация: партия ждёт в очереди
        else:
            done.append(b)
        new = TRANSITIONS[(state, event)]
        if new == "RECOVERING":
            done.extend(backlog)  # повторная обработка очереди
            backlog.clear()
        print(f"  партия {b}: {event:5} {state} -> {new}, очередь {backlog}")
        state = new
    return sorted(done)


def dedupe(rows):
    assert all("id" in r for r in rows), "pre: у каждой строки есть id"
    seen, out = set(), []
    for r in rows:
        if r["id"] not in seen:
            seen.add(r["id"])
            out.append(r)
    assert len(out) == len({r["id"] for r in out}), "post: id уникальны"
    assert len(out) <= len(rows), "post: строк не больше, чем было"
    return out


print("fail-fast:")
print("  обработано:", fail_fast(range(1, 7)))
print("конечный автомат:")
print("  обработано:", state_machine(range(1, 7)))
print("DbC:")
print("  ", dedupe([{"id": 1}, {"id": 1}, {"id": 2}]))
try:
    dedupe([{"id": 1}, {"name": "x"}])
except AssertionError as e:
    print("   нарушен контракт:", e)
