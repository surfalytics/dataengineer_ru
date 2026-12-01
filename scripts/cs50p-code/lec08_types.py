# Все привычные типы уже классы
print(type(50))
print(type("hello, world"))
print(type([]))
print(type(list()))
print(type({}))
print(type(dict()))

# Методы лежат в классе: два способа вызвать одно и то же
print("  Hello  ".strip())
print(str.strip("  Hello  "))
numbers = []
list.append(numbers, 7)       # то же, что numbers.append(7)
print(numbers)
