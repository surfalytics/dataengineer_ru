"""Глава 3: DuckDB отклоняет строки, которые нарушают внешний ключ и CHECK."""
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE customer (customer_id INTEGER PRIMARY KEY, name VARCHAR)")
con.execute("""CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customer (customer_id))""")
con.execute("CREATE TABLE products (product_id INTEGER PRIMARY KEY, stock INTEGER CHECK (stock >= 0))")
con.execute("INSERT INTO customer VALUES (1, 'Daniella Peters')")
con.execute("INSERT INTO products VALUES (1, 10)")

bad = {
    "дубль первичного ключа": "INSERT INTO customer VALUES (1, 'Копия')",
    "заказ без клиента (внешний ключ)": "INSERT INTO orders VALUES (101, 99)",
    "отрицательный остаток (CHECK)": "UPDATE products SET stock = stock - 15 WHERE product_id = 1",
}
for label, sql in bad.items():
    try:
        con.execute(sql)
        print(f"{label}: принято (ошибка!)")
    except duckdb.Error as e:
        print(f"{label}: {type(e).__name__}")
print("остаток после отказа:", con.execute("SELECT stock FROM products").fetchone()[0])
