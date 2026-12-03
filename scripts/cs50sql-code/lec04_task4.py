# Задание 4: мягкое удаление и возврат записи без триггеров.
import duckdb

con = duckdb.connect()
con.sql("CREATE SEQUENCE collections_id START 1")
con.sql("""
    CREATE TABLE collections (
        id INTEGER PRIMARY KEY DEFAULT nextval('collections_id'),
        title VARCHAR,
        accession_number VARCHAR UNIQUE,
        deleted INTEGER DEFAULT 0
    )
""")
con.sql("""
    INSERT INTO collections (title, accession_number) VALUES
        ('Farmers Working at Dawn', '56.257'),
        ('Imaginative Landscape', '56.496'),
        ('Profusion of Flowers', '56.257b')
""")
con.sql("""
    CREATE VIEW current_collections AS
    SELECT id, title, accession_number FROM collections WHERE deleted = 0
""")


def current():
    return [r[0] for r in con.sql("SELECT title FROM current_collections ORDER BY id").fetchall()]


def soft_delete(accession_number):
    con.execute("UPDATE collections SET deleted = 1 WHERE accession_number = ?", [accession_number])


def add(title, accession_number):
    # Нет такого номера: новая строка. Номер есть: вернуть строку (deleted = 0).
    con.execute(
        """INSERT INTO collections (title, accession_number) VALUES (?, ?)
           ON CONFLICT (accession_number) DO UPDATE SET deleted = 0""",
        [title, accession_number],
    )


print("Сначала:      ", current())
soft_delete("56.496")
print("После удаления:", current())
add("Imaginative Landscape", "56.496")
print("После возврата:", current())
add("Peonies and Butterflies", "56.100")
print("Новая запись:  ", current())
print("Всего строк в таблице:", con.sql("SELECT COUNT(*) FROM collections").fetchone()[0])
