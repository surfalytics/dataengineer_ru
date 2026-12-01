# Условие if / elif / else: фигурных скобок нет, есть двоеточие и отступ
def compare(x, y):
    if x < y:
        print("x is less than y")
    elif x > y:
        print("x is greater than y")
    else:
        print("x is equal to y")


compare(1, 2)
compare(5, 3)
compare(4, 4)
