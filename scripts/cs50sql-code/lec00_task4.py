# Задание 4: функция "топ-N книг". Рейтинг по убыванию, при равенстве - больше голосов.
from lec00_books import connect


def top_books(con, n):
    """Возвращает n лучших книг: список (title, rating, votes)."""
    query = """
        SELECT "title", "rating", "votes"
        FROM "longlist"
        ORDER BY "rating" DESC, "votes" DESC
        LIMIT ?
    """
    return con.execute(query, [n]).fetchall()


con = connect()
for title, rating, votes in top_books(con, 5):
    print(f"{rating:.2f}  {votes:>6}  {title}")
