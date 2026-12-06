"""Глава 6: идея job bookmark в Glue. Запоминаем максимум transaction_id и читаем только новое."""
import duckdb

con = duckdb.connect()
con.sql("CREATE TABLE audit (transaction_id INT, amount INT)")
con.sql("INSERT INTO audit SELECT i, i * 10 FROM range(1, 6) t(i)")
bookmark = 0  # Glue хранит это значение между запусками


def run_job():
    """Один запуск job: читаем строки выше закладки и сдвигаем закладку."""
    global bookmark
    rows = con.sql(f"SELECT * FROM audit WHERE transaction_id > {bookmark} ORDER BY 1").fetchall()
    if rows:
        bookmark = max(r[0] for r in rows)
    return rows


print("запуск 1:", run_job(), "закладка =", bookmark)
con.sql("INSERT INTO audit VALUES (6, 60), (8, 80)")  # пропуски в номерах разрешены
print("запуск 2:", run_job(), "закладка =", bookmark)
con.sql("UPDATE audit SET amount = 999 WHERE transaction_id = 3")  # изменение старой строки
con.sql("DELETE FROM audit WHERE transaction_id = 1")  # удаление
print("запуск 3:", run_job(), "закладка =", bookmark)
print("в таблице сейчас:", con.sql("SELECT * FROM audit ORDER BY 1").fetchall())
