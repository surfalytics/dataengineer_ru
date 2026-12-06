"""Глава 10: каталог, retention и lineage в DuckDB. Запуск: python3 -I ch10_governance.py"""
import pathlib
import duckdb

sql = pathlib.Path(__file__).with_name("ch10_governance.sql").read_text()
con = duckdb.connect()
# Делим файл на блоки по меткам «-- ### имя»; первый блок без метки — настройка.
blocks = [("setup", sql.split("-- ### ")[0])]
for chunk in sql.split("-- ### ")[1:]:
    name, _, body = chunk.partition("\n")
    blocks.append((name.strip(), body))
for name, body in blocks:
    for stmt in [s.strip() for s in body.split(";") if s.strip()]:
        res = con.execute(stmt)
        if stmt.lstrip().upper().startswith(("SELECT", "WITH")):
            print(f"[{name}]")
            for row in res.fetchall():
                print(row)
