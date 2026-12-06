# Приблизительный count distinct: быстрее и почти так же точно
import duckdb

con = duckdb.connect()
row = con.sql("""
SELECT count(DISTINCT user_id) AS exact_users,
       approx_count_distinct(user_id) AS approx_users
FROM (SELECT hash(i) % 200000 AS user_id FROM range(2000000) t(i))
""").fetchone()
exact, approx = row
print("точно:", exact)
print("приблизительно:", approx)
print(f"ошибка: {abs(approx - exact) / exact:.2%}")
