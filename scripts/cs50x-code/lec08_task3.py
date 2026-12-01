# Задача 3: собрать HTML-таблицу телефонной книги и экранировать ввод пользователя.
import html

people = [("Kelly", "+1-617-495-1000"), ("David", "+1-617-495-1000"), ("<b>Eve</b>", "+1-949-468-2750")]


def phonebook(rows):
    lines = ["<table>", "  <thead><tr><th>Name</th><th>Number</th></tr></thead>", "  <tbody>"]
    for name, number in rows:
        lines.append(f"    <tr><td>{html.escape(name)}</td><td>{html.escape(number)}</td></tr>")
    lines += ["  </tbody>", "</table>"]
    return "\n".join(lines)


print(phonebook(people))
