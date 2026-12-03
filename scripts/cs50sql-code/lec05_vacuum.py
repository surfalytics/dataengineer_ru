# Размер файла базы после удаления индексов. В DuckDB место отдаёт CHECKPOINT.
import os
import tempfile

import duckdb

path = os.path.join(tempfile.mkdtemp(), "movies.duckdb")
con = duckdb.connect(path)
con.sql("""
    CREATE TABLE stars AS
    SELECT i % 100000 + 1 AS person_id, hash(i) % 400000 + 1 AS movie_id
    FROM range(1, 1400001) AS t(i)
""")
con.sql("CREATE INDEX person_index ON stars (person_id)")
con.sql("CHECKPOINT")


def mb():
    return round(os.path.getsize(path) / 1e6)


print("с индексом, МБ:         ", mb())
con.sql("DROP INDEX person_index")
print("после DROP INDEX, МБ:   ", mb())
con.sql("VACUUM")
print("после VACUUM, МБ:       ", mb())
con.sql("CHECKPOINT")
print("после CHECKPOINT, МБ:   ", mb())
