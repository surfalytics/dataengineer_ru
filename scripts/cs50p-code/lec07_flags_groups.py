# Флаг IGNORECASE, необязательная группа и выбор через |.
import re

# 1. Регистр
email = "MALAN@HARVARD.EDU"
print("без флага:", bool(re.search(r"^\w+@\w+\.edu$", email)))
print("с флагом :", bool(re.search(r"^\w+@\w+\.edu$", email, re.IGNORECASE)))

# 2. Поддомен: группа в скобках и ? после неё
no_sub = r"^\w+@\w+\.edu$"
one_sub = r"^\w+@(\w+\.)?\w+\.edu$"
many_sub = r"^\w+@(\w+\.)*\w+\.edu$"
print()
print(f"{'вход':<28}{'без':<6}{'?':<6}{'*':<6}")
for text in ["malan@harvard.edu", "malan@cs50.harvard.edu", "malan@a.cs50.harvard.edu"]:
    row = ["да" if re.search(p, text) else "-" for p in (no_sub, one_sub, many_sub)]
    print(f"{text:<28}" + "".join(f"{c:<6}" for c in row))

# 3. Точка в имени и разные домены верхнего уровня
full = r"^[\w.]+@(\w+\.)*\w+\.(com|edu|gov|net|org)$"
print()
for text in ["david.malan@cs50.harvard.edu", "info@example.org", "info@example.ru"]:
    print(f"{text:<30}{bool(re.search(full, text, re.IGNORECASE))}")
