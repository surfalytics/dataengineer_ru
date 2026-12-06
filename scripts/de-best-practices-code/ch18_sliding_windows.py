"""Глава 18: скользящие окна, как в ранней версии Dataminr.
Считаем сообщения одного кластера по минутным слотам и складываем слоты в окна 1, 5 и 10 минут.
Данные выдуманы, генератор с фиксированным seed."""
import random

rng = random.Random(42)

# сообщений в минуту: кластер растёт медленно
per_minute = [1, 1, 2, 2, 3, 4, 5, 6, 7, 8]
stamps = sorted(m * 60 + rng.randrange(60) for m, n in enumerate(per_minute) for _ in range(n))

slots = [0] * len(per_minute)
for s in stamps:
    slots[s // 60] += 1

limits = {1: 9, 5: 20, 10: 35}  # порог «вирусности» для окна из N слотов
print("слоты по минутам:", slots)
for minute in range(len(slots)):
    row = []
    for width, limit in limits.items():
        if minute + 1 >= width:
            total = sum(slots[minute + 1 - width:minute + 1])
            flag = "ALERT" if total >= limit else "-"
            row.append(f"{width} мин={total} {flag}")
    print(f"минута {minute + 1:2d}:", " | ".join(row))
