"""Цикл оркестрации на краю: готовность потоков и свежесть KB."""

# Когда приходили обновления (мс от начала звонка)
VOICE_UPDATES = [0, 90, 240, 2000, 30000]
SCREEN_UPDATES = [400, 2100, 28000]          # раз в ~2 с, но с пропусками
KB_REFRESH = [0, 30000]                      # секунды хранения считаем отдельно

SCREEN_CADENCE, SCREEN_GRACE = 2000, 500     # 2.5 с: дальше экран считаем устаревшим


def last_age(updates, now):
    past = [u for u in updates if u <= now]
    return None if not past else now - past[-1]


def voice_state(now):
    age = last_age(VOICE_UPDATES, now)
    return "missing" if age is None else "ready" if age <= 200 else "degraded"


def screen_state(now):
    age = last_age(SCREEN_UPDATES, now)
    if age is None:
        return "missing"
    return "ready" if age <= SCREEN_CADENCE + SCREEN_GRACE else "stale: берём прошлый кадр"


def kb_band(age_hours):
    return "fresh" if age_hours < 1 else "aging" if age_hours <= 24 else "stale"


print("t, мс | voice    | screen                   | KB")
for now in (100, 250, 505, 2050, 30100):
    print(f"{now:>5} | {voice_state(now):<8} | {screen_state(now):<24} | ready")

print("--- свежесть KB-чанков ---")
for h in (0.2, 5, 30):
    print(f"возраст {h:>4} ч -> {kb_band(h)}")
