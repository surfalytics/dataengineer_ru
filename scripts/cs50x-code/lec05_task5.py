# Хеш-таблица: корзины как списки, простая хеш-функция и подсчёт коллизий
BUCKETS = 8


def my_hash(word):
    # Сумма кодов символов по модулю числа корзин
    return sum(ord(ch) for ch in word) % BUCKETS


words = ["kafka", "spark", "dbt", "airflow", "flink", "hive", "duckdb", "trino"]

table = [[] for _ in range(BUCKETS)]  # 8 пустых корзин
for word in words:
    table[my_hash(word)].append(word)

for number, bucket in enumerate(table):
    print(number, bucket)

used = sum(1 for bucket in table if bucket)
print("коллизий:", len(words) - used)


def contains(word):
    # Считаем номер корзины и ищем только в ней
    return word in table[my_hash(word)]


print("есть flink:", contains("flink"))
print("есть redis:", contains("redis"))
