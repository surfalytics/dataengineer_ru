# Состояние гонки: два лайка приходят одновременно, а лайков прибавился один
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, likes INTEGER)")
con.execute("INSERT INTO posts VALUES (1, 100)")


def likes():
    return con.execute("SELECT likes FROM posts WHERE id = 1").fetchone()[0]


# Плохо: читаем, считаем в Python, пишем. Два пользователя, шаги вперемежку.
a = likes()                                                    # A читает 100
b = likes()                                                    # B читает 100
con.execute("UPDATE posts SET likes = ? WHERE id = 1", (a + 1,))  # A пишет 101
con.execute("UPDATE posts SET likes = ? WHERE id = 1", (b + 1,))  # B пишет 101
print("Прочитали-посчитали-записали:", likes(), "(ждали 102)")

# Хорошо: одна команда, база сама читает и пишет без разрыва
con.execute("UPDATE posts SET likes = 100 WHERE id = 1")
con.execute("UPDATE posts SET likes = likes + 1 WHERE id = 1")  # лайк A
con.execute("UPDATE posts SET likes = likes + 1 WHERE id = 1")  # лайк B
print("Одна команда UPDATE         :", likes())
