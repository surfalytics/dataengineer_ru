def connection_string(host, port, user):
    return f"{user}@{host}:{port}"


params = ["db.local", 5432, "etl"]
settings = {"host": "db.local", "port": 5432, "user": "etl"}

print(connection_string(params[0], params[1], params[2]))
print(connection_string(*params))  # * раскладывает список по позициям
print(connection_string(**settings))  # ** раскладывает словарь по именам

try:
    connection_string(settings)  # словарь без ** — это один аргумент
except TypeError as error:
    print("TypeError:", error)

# Распаковка при присваивании
first, last = "Ada Lovelace".split(" ")
print(first, last)
try:
    first, last = "Ada King Lovelace".split(" ")
except ValueError as error:
    print("ValueError:", error)
first, *rest = "Ada King Lovelace".split()
print(first, rest)
