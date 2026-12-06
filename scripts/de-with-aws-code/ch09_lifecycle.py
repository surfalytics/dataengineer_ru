"""Правило S3 Lifecycle из книги: в какой класс хранения попадает объект в каждом возрасте."""

RULES = [  # (возраст в днях, класс)
    (30, "Standard-IA"),
    (90, "Glacier Instant Retrieval"),
    (365, "Glacier Deep Archive"),
]
DELETE_AFTER = 1095  # 3 года


def storage_class(age_days):
    if age_days >= DELETE_AFTER:
        return "удалён"
    current = "Standard"
    for start, name in RULES:
        if age_days >= start:
            current = name
    return current


for age in [5, 30, 89, 120, 400, 1095]:
    print(f"{age:5} дн. -> {storage_class(age)}")
