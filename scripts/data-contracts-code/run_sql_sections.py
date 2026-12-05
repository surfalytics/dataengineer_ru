"""Запускает секции ch01_active_customers.sql через duckdb CLI и печатает вывод каждой."""
import re, subprocess, sys
text = open(sys.argv[1]).read()
parts = re.split(r"^-- @(\w+)\n", text, flags=re.M)
sections = dict(zip(parts[1::2], parts[2::2]))
for name, sql in sections.items():
    if name == "setup":
        continue
    out = subprocess.run(["duckdb", ":memory:", "-c", sections["setup"], "-c", sql], capture_output=True, text=True).stdout
    print(f"### {name}\n{out}")
