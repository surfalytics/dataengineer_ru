# stdin: C
# SQL внутри Python: стандартный модуль sqlite3, заполнитель ?
import sqlite3

con = sqlite3.connect(":memory:")  # база живёт только в памяти
con.row_factory = sqlite3.Row      # строки работают как словари
con.execute("CREATE TABLE favorites (language TEXT, problem TEXT)")
con.executemany(
    "INSERT INTO favorites VALUES (?, ?)",
    [("Python", "Mario"), ("C", "Hello, World"), ("C", "Tideman"),
     ("Python", "Hello, World"), ("Scratch", "Mario"), ("C", "Mario")],
)

favorite = input()  # то, что ввёл человек

rows = con.execute(
    "SELECT COUNT(*) AS n FROM favorites WHERE language = ?", (favorite,)
).fetchall()
row = rows[0]
print("Нашли строк:", len(rows))
print(f"Любят {favorite}:", row["n"])

# Забыли передать значение для ?
try:
    con.execute("SELECT COUNT(*) AS n FROM favorites WHERE language = ?")
except sqlite3.ProgrammingError as error:
    print("Ошибка:", error)
