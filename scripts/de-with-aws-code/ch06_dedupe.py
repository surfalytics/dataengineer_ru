"""Глава 6: Kinesis гарантирует at-least-once, поэтому повторы убираем сами."""
import duckdb

con = duckdb.connect()
con.sql("""
    CREATE TABLE events AS SELECT * FROM (VALUES
        ('e1', 'rent',    101),
        ('e2', 'buy',     102),
        ('e2', 'buy',     102),   -- повторная доставка того же сообщения
        ('e3', 'trailer', 103),
        ('e1', 'rent',    101)    -- и ещё один повтор
    ) t(event_id, event_type, film_id)
""")
print("строк до:", con.sql("SELECT count(*) FROM events").fetchone()[0])
print(con.sql("""
    SELECT DISTINCT ON (event_id) event_id, event_type, film_id
    FROM events ORDER BY event_id
""").df().to_string(index=False))
