# Задача 3: журнал продаж без триггера. Продажа и запись в журнал идут в одной транзакции.
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE collections (title TEXT PRIMARY KEY)")
con.execute("CREATE TABLE deals (title TEXT, action TEXT)")
con.execute("INSERT INTO collections VALUES ('Spring outing'), ('Tile Lunette')")


def sell(title):
    """Удаляем картину и записываем продажу. Оба шага вместе или ни одного."""
    con.execute("BEGIN")
    try:
        sold = con.execute("DELETE FROM collections WHERE title = ? RETURNING title", [title]).fetchall()
        for (t,) in sold:
            con.execute("INSERT INTO deals VALUES (?, 'sold')", [t])
        con.execute("COMMIT")
    except duckdb.Error:
        con.execute("ROLLBACK")
        raise


def buy(title):
    """Добавляем картину и записываем покупку."""
    con.execute("BEGIN")
    try:
        con.execute("INSERT INTO collections VALUES (?)", [title])
        con.execute("INSERT INTO deals VALUES (?, 'bought')", [title])
        con.execute("COMMIT")
    except duckdb.Error:
        con.execute("ROLLBACK")
        raise


sell("Spring outing")
buy("Peonies and butterfly")
try:
    buy("Tile Lunette")  # такая картина уже есть: откат, в журнал ничего не попадает
except duckdb.Error as e:
    print("ошибка:", type(e).__name__)

print(con.execute("SELECT * FROM deals").fetchall())
print(con.execute("SELECT title FROM collections ORDER BY title").fetchall())
