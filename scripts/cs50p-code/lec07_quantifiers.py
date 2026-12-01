# Квантификаторы: сколько раз повторять символ.
import re

# 1. Почта: что-то слева от @ и что-то справа
inputs = ["malan@harvard.edu", "malan@", "@"]
for pattern in (r".*@.*", r".+@.+"):
    print(pattern)
    for text in inputs:
        found = "совпало" if re.search(pattern, text) else "нет"
        print(f"  {text!r:<22}{found}")

# 2. Все квантификаторы на одной строке: что именно нашёл шаблон
print()
for pattern in ("a*", "a+", "a?", "a{2}", "a{2,3}"):
    m = re.search(pattern, "caaat")
    print(f"{pattern:<8}нашёл {m.group()!r} с позиции {m.start()}")
