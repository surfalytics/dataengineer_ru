# Задача 2: проверка полей формы на стороне сервера. Браузеру доверять нельзя.
import re

RULES = {
    "email": r"[^@\s]+@[^@\s]+\.edu",
    "phone": r"\d{3}-\d{3}-\d{4}",
    "zip": r"\d{5}",
}


def validate(form):
    """Возвращает список полей, которые не прошли проверку."""
    return [field for field, pattern in RULES.items()
            if not re.fullmatch(pattern, form.get(field, ""))]


good = {"email": "malan@harvard.edu", "phone": "617-495-1000", "zip": "02138"}
bad = {"email": "David", "phone": "617-495-1000", "zip": "2138"}
print(validate(good))
print(validate(bad))
print(validate({}))
