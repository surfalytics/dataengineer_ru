"""Стили распределения Redshift: EVEN, KEY и ALL на 4 slices. Считаем, где лежат строки для JOIN."""
import hashlib
import random

SLICES = 4
random.seed(3)

products = [f"P{i:04d}" for i in range(200)]            # таблица измерений
sales = [random.choice(products) for _ in range(2000)]  # таблица фактов: product_id каждой продажи


def key_slice(value):
    """KEY: slice определяет хеш значения (md5, чтобы результат не зависел от запуска)."""
    return int(hashlib.md5(value.encode()).hexdigest(), 16) % SLICES


# EVEN: строки раздаются по кругу, ключ не важен
even_fact = {i: i % SLICES for i in range(len(sales))}
even_dim = {p: i % SLICES for i, p in enumerate(products)}
local = sum(1 for i, p in enumerate(sales) if even_fact[i] == even_dim[p])
print(f"EVEN + EVEN: JOIN без пересылки у {local / len(sales):.0%} продаж")

# KEY на обеих таблицах: строки с одним product_id всегда на одном slice
fact_key = [key_slice(p) for p in sales]
dim_key = {p: key_slice(p) for p in products}
local = sum(1 for p, s in zip(sales, fact_key) if dim_key[p] == s)
print(f"KEY  + KEY : JOIN без пересылки у {local / len(sales):.0%} продаж")

# ALL для маленькой таблицы измерений: копия на каждом slice
print(f"EVEN + ALL : JOIN без пересылки у 100% продаж, но dimension хранится {SLICES} раза")

# Фильтр WHERE product_id = 'P0042': сколько slices работают
target = "P0042"
even_slices = {even_fact[i] for i, p in enumerate(sales) if p == target}
key_slices = {key_slice(p) for p in sales if p == target}
print(f"WHERE product_id = '{target}': EVEN работает на {len(even_slices)} slices, KEY на {len(key_slices)}")

# Перекос: KEY по столбцу с одним частым значением
countries = random.choices(["US", "DE", "FR", "PL"], weights=[70, 15, 10, 5], k=2000)
load = [0] * SLICES
for c in countries:
    load[key_slice(c)] += 1
print("KEY по country, строк на slice:", load)
print("KEY по product_id, строк на slice:", [sum(1 for p in sales if key_slice(p) == s) for s in range(SLICES)])
