# Целые типы в DuckDB: размер задаёт диапазон, выход за диапазон даёт ошибку
import duckdb

con = duckdb.connect()

for name, size in [("TINYINT", 1), ("SMALLINT", 2), ("INTEGER", 4), ("BIGINT", 8)]:
    hi = 2 ** (8 * size - 1) - 1
    print(f"{name:9} размер {size}: от {-hi - 1:,} до {hi:,}")
print("UTINYINT  размер 1: от 0 до 255 (без знака)")

for query in ["SELECT 127::TINYINT + 1::TINYINT", "SELECT 300::UTINYINT"]:
    try:
        con.sql(query).fetchall()
    except duckdb.Error as e:
        print("Ошибка:", str(e).splitlines()[0])
