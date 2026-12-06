import random
from collections import Counter
from datetime import date, timedelta

# Синтетические данные: 5000 человек, 30 почтовых индексов, даты рождения за 60 лет
rng = random.Random(7)
start = date(1960, 1, 1)
people = [
    (
        f"{rng.randrange(10000, 10030)}",
        rng.choice("MF"),
        start + timedelta(days=rng.randrange(60 * 365)),
    )
    for _ in range(5000)
]

# Имён нет, остались только три «безобидных» поля
counts = Counter(people)
unique = sum(1 for key in people if counts[key] == 1)
print(f"людей: {len(people)}")
print(f"однозначно узнаваемы по индексу + полу + дате рождения: {unique / len(people):.1%}")
