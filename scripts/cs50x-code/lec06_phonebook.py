# Телефонная книга тремя способами
people_list = [
    {"name": "Ada", "number": "+1-555-0100"},
    {"name": "Linus", "number": "+1-555-0101"},
    {"name": "Grace", "number": "+1-555-0102"},
]
people = {
    "Ada": "+1-555-0100",
    "Linus": "+1-555-0101",
    "Grace": "+1-555-0102",
}

for name in ["Linus", "Ann"]:
    # список словарей: идём по элементам, как в линейном поиске
    for person in people_list:
        if person["name"] == name:
            print(f"list: found {person['number']}")
            break
    else:
        print("list: not found")

    # словарь: один вопрос — и готово
    if name in people:
        print(f"dict: found {people[name]}")
    else:
        print("dict: not found")
