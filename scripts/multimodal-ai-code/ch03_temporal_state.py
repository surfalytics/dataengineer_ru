"""Глава 3: temporal state assembly. События приходят не по порядку и с дублями.
Состояние сессии обновляется по event time, а не пересчитывается заново."""

# (event_id, event_time, тип, данные)
EVENTS = {
    "e1": ("10:01:12", "document", {"received": "passport"}),
    "e2": ("10:01:14", "biometric", {"confidence": 0.62}),
    "e3": ("10:01:40", "biometric", {"confidence": 0.88}),
    "e4": ("10:02:04", "aml", {"score": 0.35, "income_mismatch": True}),
    "e5": ("10:02:30", "voice", {"intent": "explain_income"}),
}
ARRIVAL = ["e1", "e4", "e3", "e2", "e2", "e5"]  # e4 раньше e3, e2 поздно и дважды


def new_state():
    return {"seen": [], "docs": [], "bio": None, "bio_time": "", "aml": None,
            "income_mismatch": False, "intents": []}


def apply(state, event_id):
    """Идемпотентное обновление. Возвращает (state, статус)."""
    if event_id in state["seen"]:
        return state, "дубль: пропущен"
    time, kind, data = EVENTS[event_id]
    status = "применён"
    state["seen"].append(event_id)
    if kind == "document":
        state["docs"].append(data["received"])
    elif kind == "biometric":
        if time >= state["bio_time"]:  # перезаписываем, только если событие новее по event time
            state["bio"], state["bio_time"] = data["confidence"], time
        else:
            status = "опоздал: поле не тронуто"
    elif kind == "aml":
        state["aml"], state["income_mismatch"] = data["score"], data["income_mismatch"]
    elif kind == "voice":
        state["intents"].append(data["intent"])
    return state, status


def escalate(state):
    low_bio = state["bio"] is not None and state["bio"] < 0.7
    return state["income_mismatch"] or low_bio


state = new_state()
for eid in ARRIVAL:
    state, status = apply(state, eid)
    print(f"{eid} {EVENTS[eid][0]}  {status:<26} bio={state['bio']}  escalate={escalate(state)}")

# Replay: пересобираем состояние из журнала событий в порядке event time.
replayed = new_state()
for eid in sorted(EVENTS, key=lambda e: EVENTS[e][0]):
    replayed, _ = apply(replayed, eid)

keys = ["docs", "bio", "aml", "income_mismatch", "intents"]
same = all(state[k] == replayed[k] for k in keys)
print("replay даёт то же состояние:", same)
