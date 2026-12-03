# Задача 4: импорт CSV без столбца id. Пустая дата становится NULL.
import os
import tempfile

import duckdb

con = duckdb.connect()
con.execute("CREATE SEQUENCE collections_seq")
con.execute("""
    CREATE TABLE collections (
        id INTEGER PRIMARY KEY DEFAULT nextval('collections_seq'),
        title TEXT NOT NULL,
        accession_number TEXT NOT NULL UNIQUE,
        acquired DATE
    )
""")

csv_text = """title,accession_number,acquired
Profusion of flowers,56.257,1956-04-12
Imaginative landscape,56.496,
Peonies and butterfly,06.1899,1906-01-01
"""

with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, "mfa.csv")
    with open(path, "w", encoding="utf-8") as f:
        f.write(csv_text)
    # В списке столбцов нет id: его выдаст последовательность
    con.execute(f"COPY collections (title, accession_number, acquired) FROM '{path}' (HEADER)")

for row in con.execute("SELECT * FROM collections ORDER BY id").fetchall():
    print(row)
print("строк с acquired IS NULL:", con.execute("SELECT count(*) FROM collections WHERE acquired IS NULL").fetchone()[0])
