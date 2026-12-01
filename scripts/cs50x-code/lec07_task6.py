# Задача 6: заполнитель ? делает вредный ввод обычным значением
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE tickets (city TEXT, owner TEXT)")
con.executemany("INSERT INTO tickets VALUES (?, ?)",
                [("Москва", "Аня"), ("Казань", "Борис"), ("Пермь", "Вера")])

evil = "x' OR '1'='1"  # условие '1'='1' всегда истинно


def find_bad(city):
    query = f"SELECT owner FROM tickets WHERE city = '{city}'"
    return [row[0] for row in con.execute(query)]


def find_good(city):
    return [row[0] for row in con.execute("SELECT owner FROM tickets WHERE city = ?", (city,))]


print("Склейка, город Казань:", find_bad("Казань"))
print("Склейка, вредный ввод:", find_bad(evil))
print("Заполнитель, вредный ввод:", find_good(evil))

# Вредную строку можно и сохранить: она останется текстом
con.execute("INSERT INTO tickets VALUES (?, ?)", (evil, "Гоша"))
print("Сохранили и нашли:", find_good(evil))
