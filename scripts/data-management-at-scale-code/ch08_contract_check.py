from datetime import date

# Data contract как запись метаданных (по мотивам примера 8-1 из книги).
# Элементы данных названы по идентификатору (GUID), а не по пути к файлу.
contract = {
    "agreement_id": "1342",
    "provider": "orders",
    "consumer": "finance",
    "scope": ["PRODUCTION"],              # где можно использовать данные
    "purpose": ["FINANCIAL_REPORTING"],   # для чего можно использовать
    "data_elements": ["e1", "e2", "e3"],
    "starting_date": date(2026, 1, 1),
    "expiration_date": None,
    "approved": True,
}

# Каталог: идентификатор элемента -> (имя колонки, метка безопасности)
catalog = {
    "e1": ("order_id", "General"),
    "e2": ("customer_name", "Confidential"),
    "e3": ("card_number", "Highly Confidential"),
}

# Какие метки видит каждая цель использования (читает PDP)
visible = {"FINANCIAL_REPORTING": {"General", "Confidential"}}


def decide(consumer, purpose, env, today=date(2026, 12, 6)):
    """Простое решение PDP: контракт, срок, среда, цель, метки колонок."""
    if contract["consumer"] != consumer:
        return "отказ: нет контракта"
    if not contract["approved"] or today < contract["starting_date"]:
        return "отказ: контракт не действует"
    if contract["expiration_date"] and today > contract["expiration_date"]:
        return "отказ: срок контракта истёк"
    if env not in contract["scope"]:
        return f"отказ: среда {env} вне scope"
    if purpose not in contract["purpose"]:
        return f"отказ: цель {purpose} не в контракте"
    columns = []
    for guid in contract["data_elements"]:
        name, label = catalog[guid]
        ok = label in visible[purpose]
        columns.append(name if ok else f"{name} (маска)")
    return "доступ: " + ", ".join(columns)


requests = [
    ("finance", "FINANCIAL_REPORTING", "PRODUCTION"),
    ("finance", "DATA_SCIENCE", "PRODUCTION"),
    ("finance", "FINANCIAL_REPORTING", "DEVELOPMENT"),
    ("marketing", "AD_HOC_USAGE", "PRODUCTION"),
]
for consumer, purpose, env in requests:
    print(consumer, purpose, env, "->", decide(consumer, purpose, env))
