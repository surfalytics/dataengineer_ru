# Ограничения защищают таблицу: смотрим на ошибки, которые показал лектор.
import duckdb

con = duckdb.connect()  # база в памяти
con.execute("CREATE SEQUENCE collections_seq")
con.execute("""
    CREATE TABLE collections (
        id INTEGER PRIMARY KEY DEFAULT nextval('collections_seq'),
        title TEXT NOT NULL,
        accession_number TEXT NOT NULL UNIQUE,
        acquired DATE
    )
""")
con.execute("INSERT INTO collections (title, accession_number) VALUES ('Spring outing', '14.76')")


def try_sql(label, sql):
    """Выполняем запрос и печатаем первую строку ошибки, если она есть."""
    try:
        con.execute(sql)
        print(f"{label}: ok")
    except duckdb.Error as e:
        print(f"{label}: {type(e).__name__}: {str(e).splitlines()[0]}")


# 1. Тот же accession_number второй раз
try_sql("UNIQUE", "INSERT INTO collections (title, accession_number) VALUES ('Spring outing', '14.76')")
# 2. Название картины без значения
try_sql("NOT NULL", "INSERT INTO collections (title, accession_number) VALUES (NULL, '00.001')")
# 3. Вставка нескольких строк: вторая строка нарушает UNIQUE
try_sql("многострочный INSERT", """
    INSERT INTO collections (title, accession_number)
    VALUES ('Tile Lunette', '06.2437'), ('Copy', '14.76')
""")
print("строк в таблице:", con.execute("SELECT count(*) FROM collections").fetchone()[0])

# 4. Свой id сталкивается с последовательностью: она тоже выдаст 1
con.execute("CREATE SEQUENCE items_seq")
con.execute("CREATE TABLE items (id INTEGER PRIMARY KEY DEFAULT nextval('items_seq'), title TEXT)")
con.execute("INSERT INTO items (id, title) VALUES (1, 'Свой id')")
try_sql("свой id", "INSERT INTO items (title) VALUES ('Следующая строка')")
