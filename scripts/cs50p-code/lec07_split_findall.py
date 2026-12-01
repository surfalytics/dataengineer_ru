# Другие функции модуля re: split и findall.
import re

# split: делим по нескольким разделителям сразу
tables = "orders, users;events ; logs"
print(re.split(r"\s*[,;]\s*", tables))

# findall: все совпадения, а не только первое
text = "2 files, 15 rows, 300 bytes"
print(re.findall(r"\d+", text))

# findall с группами возвращает пары: удобно собрать словарь
stats = "rows=15 bytes=300 errors=0"
pairs = re.findall(r"(\w+)=(\d+)", stats)
print(pairs)
print({key: int(value) for key, value in pairs})
