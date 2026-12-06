"""Глава 6: уведомление и событие с полным состоянием (event-carried state transfer)."""
import json

# Текущее состояние клиента живёт в системе producer.
producer_db = {
    "321125215": {
        "firstName": "Анна",
        "lastName": "Орлова",
        "address": {"city": "Казань", "country": "Россия"},
        "phoneNumber": [{"type": "mobile", "number": "+7 900 000-00-01"}],
    }
}
callbacks = 0


def producer_get(customer_id):
    """Обратный вызов к producer: нужен только при уведомлении."""
    global callbacks
    callbacks += 1
    return producer_db[customer_id]


def make_notification(customer_id):
    return {"id": customer_id}


def make_carried(customer_id):
    return {"id": customer_id, **producer_db[customer_id]}


notification = make_notification("321125215")
carried = make_carried("321125215")
print("уведомление, символов:", len(json.dumps(notification, ensure_ascii=False)))
print("событие с состоянием, символов:", len(json.dumps(carried, ensure_ascii=False)))

# Consumer 1 получает уведомление и сам идёт за состоянием.
local_copy_1 = {notification["id"]: producer_get(notification["id"])}

# Consumer 2 получает событие с состоянием и строит копию без вызовов.
local_copy_2 = {}
applied = 0
for event in [carried, carried]:  # at-least-once: то же событие пришло дважды
    if local_copy_2.get(event["id"]) != {k: v for k, v in event.items() if k != "id"}:
        applied += 1
    local_copy_2[event["id"]] = {k: v for k, v in event.items() if k != "id"}

print("вызовов к producer у consumer 1:", callbacks)
print("вызовов к producer у consumer 2: 0")
print("копии совпадают:", local_copy_1 == local_copy_2)
print("событие пришло 2 раза, состояние изменилось раз:", applied)
