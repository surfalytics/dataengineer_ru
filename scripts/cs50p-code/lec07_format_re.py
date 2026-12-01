# То же самое через регулярное выражение, захватывающие группы и оператор «морж».
import re


def fix_name(name):
    name = name.strip()
    if matches := re.search(r"^(.+), *(.+)$", name):
        name = matches.group(2) + " " + matches.group(1)
    return name


for text in ["David Malan", "Malan, David", "Malan,David", "Malan,   David", "  Hopper, Grace "]:
    print(f"{text!r:<22}-> {fix_name(text)!r}")

# Предел шаблона: он не знает, что «Jr.» не имя
print(repr(fix_name("Malan, David, Jr.")))
