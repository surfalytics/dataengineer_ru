"""DMS пишет в S3 журнал изменений (CDC) со столбцом Op. Здесь мы применяем его к старому снимку."""
import duckdb

con = duckdb.connect()
con.execute("""
CREATE TABLE snapshot AS SELECT * FROM (VALUES
  (9001, 'Иванова', 'Анна', '201-555-0001'),
  (9002, 'Петров',  'Иван', '201-555-0002')
) t(custid, lastname, firstname, phone)""")
# seq: порядок изменений. Op: I (insert), U (update), D (delete)
con.execute("""
CREATE TABLE cdc AS SELECT * FROM (VALUES
  (1, 'I', 9335, 'Smith',   'John', '201-555-9012'),
  (2, 'U', 9335, 'Smith',   'John', '201-555-9034'),
  (3, 'D', 9335, 'Smith',   'John', '201-555-9034'),
  (4, 'U', 9001, 'Иванова', 'Анна', '201-555-0099'),
  (5, 'I', 9003, 'Сидоров', 'Олег', '201-555-0003')
) t(seq, op, custid, lastname, firstname, phone)""")

# Для каждого клиента берём последнее изменение. Если это D, клиента убираем.
new_snapshot = con.execute("""
WITH last_change AS (
  SELECT * FROM cdc
  QUALIFY row_number() OVER (PARTITION BY custid ORDER BY seq DESC) = 1
)
SELECT custid, lastname, firstname, phone FROM last_change WHERE op <> 'D'
UNION ALL
SELECT * FROM snapshot WHERE custid NOT IN (SELECT custid FROM cdc)
ORDER BY custid""").fetchall()

for row in new_snapshot:
    print(row)
