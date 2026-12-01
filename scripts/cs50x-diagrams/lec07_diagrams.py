#!/usr/bin/env python3
"""CS50x lecture 7 (SQL) diagrams. Usage: lec07_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main diagram, tables of the TV shows database and their keys
D["lec07-schema"] = dict(items=[
    T("Таблицы про сериалы: связи через ключи", 0, -50, 22, "#1971c2"),
    N("genres", "genres\nshow_id (внешний ключ)\ngenre", 0, 0, "p", 330, 130),
    N("ratings", "ratings\nshow_id (внешний ключ)\nrating, votes", 0, 230, "p", 330, 130),
    N("shows", "shows\nid (первичный ключ)\ntitle, year, episodes", 560, 115, "y", 330, 130),
    N("stars", "stars\nshow_id, person_id\n(связующая таблица)", 1120, 115, "q", 330, 130),
    N("people", "people\nid (первичный ключ)\nname, birth", 1680, 115, "y", 330, 130),
], edges=[E("genres", "shows", "один ко многим"), E("ratings", "shows", "один к одному"),
          E("stars", "shows", "show_id = id"), E("stars", "people", "person_id = id")])

# own: JOIN lines up rows with equal keys
D["lec07-join"] = dict(items=[
    T("JOIN: строки с одинаковым ключом встают рядом", 0, -50, 22, "#1971c2"),
    Z("left", -20, -10, 380, 330),
    Z("right", 560, -10, 380, 330),
    Z("res", 1140, -10, 640, 330),
    N("s1", "shows\nid 386676\nThe Office", 20, 40, "y", 300, 100),
    N("s2", "shows\nid 63881\nCatweazle", 20, 190, "y", 300, 100),
    N("r1", "ratings\nshow_id 386676\nrating 9,0", 600, 40, "g", 300, 100),
    N("r2", "ratings\nshow_id 63881\nrating 7,4", 600, 190, "g", 300, 100),
    N("j1", "title: The Office\nrating: 9,0", 1180, 40, "q", 560, 100),
    N("j2", "title: Catweazle\nrating: 7,4", 1180, 190, "q", 560, 100),
], edges=[E("s1", "r1", "id = show_id"), E("s2", "r2", "id = show_id"),
          E("r1", "j1", "JOIN"), E("r2", "j2", "JOIN")])

# own: B-tree is wide and short, linear scan walks the whole column
D["lec07-btree"] = dict(items=[
    T("Индекс: широкое низкое дерево вместо просмотра всех строк", 0, -50, 22, "#1971c2"),
    N("root", "корень\nA-M | N-Z", 600, 0, "q", 300, 100),
    N("b1", "Ab-Bo", 0, 230, "p", 220, 90),
    N("b2", "Br-Ca", 280, 230, "p", 220, 90),
    N("b3", "Ch-Ko", 560, 230, "p", 220, 90),
    N("b4", "Ku-Mu", 840, 230, "p", 220, 90),
    N("b5", "N-Sm", 1120, 230, "p", 220, 90),
    N("b6", "Sn-Z", 1400, 230, "p", 220, 90),
    N("leaf", "лист: Steve Carell\nid 1", 1120, 430, "g", 300, 100),
    N("scan", "без индекса: проверяем\nвсе строки подряд", 0, 430, "r", 400, 100),
], edges=[E("root", "b1"), E("root", "b2"), E("root", "b3"), E("root", "b4"),
          E("root", "b5"), E("root", "b6"), E("b5", "leaf", "ищем Steve Carell")])

# own: lost update, two users read the same value
D["lec07-race"] = dict(items=[
    T("Состояние гонки: два лайка, а прибавился один", 0, -50, 22, "#1971c2"),
    N("ha", "Пользователь A", 0, 0, "y", 260, 80),
    N("hb", "Пользователь B", 560, 0, "y", 260, 80),
    N("a1", "1. A читает likes = 100", 0, 130, "n", 260, 80),
    N("b1", "2. B читает likes = 100", 560, 130, "n", 260, 80),
    N("a2", "3. A пишет 100 + 1 = 101", 0, 260, "p", 260, 80),
    N("b2", "4. B пишет 100 + 1 = 101", 560, 260, "p", 260, 80),
    N("db", "likes = 101\nожидали 102", 280, 410, "r", 280, 110),
    N("fix", "Решение: UPDATE ... SET likes = likes + 1\nили транзакция BEGIN ... COMMIT", 280, 600, "g", 560, 100),
], edges=[E("a1", "a2"), E("b1", "b2"), E("a2", "db"), E("b2", "db")])

# own: SQL injection by string concatenation
D["lec07-injection"] = dict(items=[
    T("SQL injection: кавычка и два дефиса отрезают проверку пароля", 0, -50, 22, "#1971c2"),
    N("in", "Ввод пользователя:\nmalan@harvard.edu'--", 0, 0, "y", 360, 110),
    N("q", "SELECT * FROM users\nWHERE username = 'malan@harvard.edu'", 560, 0, "p", 560, 110),
    N("cm", "--' AND password = '...'\nэто комментарий, база его не читает", 560, 200, "n", 560, 110),
    N("ok", "Вход без пароля", 1320, 0, "r", 280, 110),
    N("safe", "С заполнителем ?\nвесь ввод остаётся значением,\nпоиск находит 0 строк", 0, 330, "g", 460, 130),
], edges=[E("in", "q", "склейка"), E("q", "ok"), E("q", "cm", "дальше комментарий", dashed=True),
          E("in", "safe", "заполнитель ?", dashed=True)])

if __name__ == "__main__":
    run_all(D)
