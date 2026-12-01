# search, match и fullmatch: где шаблон обязан стоять.
import re

def show(func, pattern, text):
    m = func(pattern, text)
    print(f"{func.__name__:<10}{pattern:<6}{text!r:<12}-> {m.group() if m else None!r}")

for text in ("order 42", "42 items", "42"):
    show(re.search, r"\d+", text)
    show(re.match, r"\d+", text)
    show(re.fullmatch, r"\d+", text)
    print()

# $ срабатывает и перед переводом строки в конце
print(bool(re.search(r"^\d+$", "42\n")))
print(bool(re.fullmatch(r"\d+", "42\n")))
