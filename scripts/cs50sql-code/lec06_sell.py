# Процедура «продать картину»: две операции под одним именем, в одной транзакции
import duckdb

con = duckdb.connect()
con.execute("""
    CREATE TABLE collections (
        id INTEGER PRIMARY KEY, title VARCHAR NOT NULL, deleted TINYINT NOT NULL DEFAULT 0
    )
""")
con.execute("""
    INSERT INTO collections VALUES
        (1, 'Farmers working at dawn', 0), (2, 'Imaginative landscape', 0), (3, 'Profusion of flowers', 0)
""")
con.execute("CREATE SEQUENCE transactions_seq")
con.execute("""
    CREATE TABLE transactions (
        id INTEGER PRIMARY KEY DEFAULT nextval('transactions_seq'),
        title VARCHAR NOT NULL,
        action VARCHAR NOT NULL CHECK (action IN ('bought', 'sold'))
    )
""")


def sell(sold_id):
    """Помечает картину как удалённую и пишет продажу в transactions."""
    con.execute("BEGIN")
    try:
        # условие deleted = 0 защищает от повторной продажи
        changed = con.execute(
            "UPDATE collections SET deleted = 1 WHERE id = ? AND deleted = 0", [sold_id]
        ).fetchone()[0]
        if changed == 0:
            raise ValueError(f"картина {sold_id} не найдена или уже продана")
        con.execute(
            "INSERT INTO transactions (title, action) "
            "SELECT title, 'sold' FROM collections WHERE id = ?",
            [sold_id],
        )
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise


sell(2)
print("после первой продажи:", con.sql("SELECT id, title, action FROM transactions").fetchall())
try:
    sell(2)
except ValueError as e:
    print("вторая продажа:", e)
print("строк в transactions:", con.sql("SELECT count(*) FROM transactions").fetchone()[0])
