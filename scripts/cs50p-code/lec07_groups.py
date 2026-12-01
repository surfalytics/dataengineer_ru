# Что возвращает re.search: объект совпадения и его группы.
import re

m = re.search(r"^(.+), (.+)$", "Malan, David")
print(m)
print("group(0):", m.group(0))
print("group(1):", m.group(1))
print("group(2):", m.group(2))
print("groups() :", m.groups())

# Нет совпадения: вместо объекта приходит None
print(re.search(r"^(.+), (.+)$", "David Malan"))

# Группа, которая не участвовала в совпадении, даёт None
m = re.search(r"^(\w+)@(\w+\.)?harvard\.edu$", "malan@harvard.edu")
print(m.groups())

# Незахватывающая группа (?:...) группирует, но не попадает в результат
m = re.search(r"^(\w+)@(?:\w+\.)?harvard\.edu$", "malan@cs50.harvard.edu")
print(m.groups())
