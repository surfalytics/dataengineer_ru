# Наш пример: что будет, если вставить ввод пользователя в HTML как есть.
# Именно так делает innerHTML в примере с приветствием из лекции.
import html

name = "<b>David</b>"
evil = "<script>alert('hi')</script>"

for value in [name, evil]:
    raw = f"<p>hello, {value}</p>"
    safe = f"<p>hello, {html.escape(value)}</p>"
    print("как есть  :", raw)
    print("экранируем:", safe)
    print()

# Что именно заменяет html.escape
print(html.escape('& < > " \''))
