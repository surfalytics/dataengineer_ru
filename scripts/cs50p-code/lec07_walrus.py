import re

name = "Malan, David"

# Две строки...
matches = re.search(r"^(.+), *(.+)$", name)
if matches:
    print(matches.group(2), matches.group(1))

# ...и одна
if matches := re.search(r"^(.+), *(.+)$", name):
    print(matches.group(2), matches.group(1))
