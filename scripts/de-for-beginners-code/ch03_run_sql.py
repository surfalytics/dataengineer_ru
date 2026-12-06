"""Запускает ch03_practice.sql по одному оператору и печатает результаты SELECT."""
import sys
from pathlib import Path
import duckdb

sql = Path(__file__).with_name("ch03_practice.sql").read_text()
con = duckdb.connect()
for st in con.extract_statements(sql):
    con.execute(st)
    if con.description and st.type == duckdb.StatementType.SELECT:
        print(con.sql(st.query))
