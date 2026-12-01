# Практика 2: имена в одном виде «имя фамилия».
import re


def clean_name(raw):
    name = raw.strip()
    if m := re.search(r"^([^,]+), *(.+)$", name):
        name = f"{m.group(2)} {m.group(1).strip()}"
    return name


rows = ["Malan, David", "Hopper,Grace", "  Turing ,   Alan ", "Ada Lovelace"]
for row in rows:
    print(f"{row!r:<24}-> {clean_name(row)}")
