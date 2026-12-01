# Исключения: try, except, else


def to_int(text):
    try:
        n = int(text)
    except ValueError:
        return "not integer"
    else:
        return f"integer {n}"


for text in ["1", "3", "cat", "0"]:
    print(text, "->", to_int(text))

try:
    int("cat")
except ValueError as error:
    print("ValueError:", error)
