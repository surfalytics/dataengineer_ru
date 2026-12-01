# Переменные и типы в Python
counter = 0
counter += 1          # counter++ в Python нет
print(counter, type(counter))

counter = "один"      # тип можно сменить: имя просто указывает на другое значение
print(counter, type(counter))

print(type(True), type(1.5), type("a"))
print(type("a"[0]))   # отдельного типа char нет: символ тоже str
print(type(range(3)), type([1, 2]), type((1, 2)), type({"a": 1}), type({1, 2}))
