# Задача 3: пирамида из кирпичей, выровненная по правому краю
def pyramid(height):
    for row in range(1, height + 1):
        print(" " * (height - row) + "#" * row)


pyramid(4)
