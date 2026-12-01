# Регулярные выражения из лекции. Атрибут pattern в HTML проверяет всё значение целиком,
# поэтому в Python берём re.fullmatch.
import re

print("символы шаблона: что подходит и что нет")
examples = [
    (r"c.t", ["cat", "c7t"], ["ct"], "точка: любой один символ"),
    (r"ca*t", ["ct", "caaat"], ["cbt"], "звёздочка: ноль или больше"),
    (r"ca+t", ["cat", "caaat"], ["ct"], "плюс: один или больше"),
    (r"ca?t", ["ct", "cat"], ["caat"], "вопрос: ноль или один"),
    (r"a{3}", ["aaa"], ["aa", "aaaa"], "фигурные скобки: ровно три"),
    (r"a{2,4}", ["aa", "aaaa"], ["a", "aaaaa"], "от двух до четырёх"),
    (r"[0-9]", ["7"], ["x"], "любая цифра из диапазона"),
    (r"\d", ["7"], ["x"], "то же, что [0-9]"),
    (r"\D", ["x"], ["7"], "любой символ, кроме цифры"),
]
for pattern, yes, no, meaning in examples:
    assert all(re.fullmatch(pattern, t) for t in yes)
    assert not any(re.fullmatch(pattern, t) for t in no)
    print(f"  {pattern:<7} да: {', '.join(yes):<12} нет: {', '.join(no):<12} {meaning}")

print()
email = r".+@.+\.edu"          # шаблон из лекции для адреса на .edu
for value in ["malan@harvard.edu", "David", "malan@harvard.com"]:
    print(f"{value!r:<22} {bool(re.fullmatch(email, value))}")

print()
# Ошибка: точка без обратной косой черты значит «любой символ».
bad = r".+@.+.edu"
print("без экранирования:", bool(re.fullmatch(bad, "a@bxedu")), "(пропустили чужой адрес)")
print("с экранированием :", bool(re.fullmatch(email, "a@bxedu")))

print()
phone = r"\d{3}-\d{3}-\d{4}"   # американский номер
for value in ["617-495-1000", "6174951000", "(617) 495-1000"]:
    print(f"{value!r:<18} {bool(re.fullmatch(phone, value))}")

print()
# search ищет шаблон где угодно внутри. Для проверки поля это слишком мягко.
dirty = "abc617-495-1000xyz"
print("search   :", bool(re.search(phone, dirty)))
print("fullmatch:", bool(re.fullmatch(phone, dirty)))
