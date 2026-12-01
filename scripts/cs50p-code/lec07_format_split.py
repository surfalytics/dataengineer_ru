# Приведение имени к виду «имя фамилия» только через split: хрупкая версия.

def fix_name(name):
    name = name.strip()
    if "," in name:
        last, first = name.split(", ")
        name = f"{first} {last}"
    return name


for text in ["David Malan", "Malan, David", "Malan,David", "Malan, David, Jr."]:
    try:
        print(f"{text!r:<22}-> {fix_name(text)!r}")
    except ValueError as err:
        print(f"{text!r:<22}-> ValueError: {err}")
