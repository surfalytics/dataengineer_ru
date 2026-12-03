import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE sea_lions (id INTEGER, name VARCHAR)")
con.execute("CREATE TABLE migrations (id INTEGER, distance INTEGER)")
con.execute("""
    INSERT INTO sea_lions VALUES
        (101, 'Ayah'), (102, 'Spot'), (103, 'Tiger'),
        (104, 'Mabel'), (105, 'Rick'), (106, 'Jolee')
""")
con.execute("""
    INSERT INTO migrations VALUES
        (101, 1000), (102, 1531), (103, 1370), (104, 1622),
        (105, 1491), (201, 2723), (202, 1571)
""")

for kind in ["JOIN", "LEFT JOIN", "RIGHT JOIN", "FULL JOIN"]:
    rows = con.execute(f"""
        SELECT sea_lions.name, migrations.distance
        FROM sea_lions
        {kind} migrations ON migrations.id = sea_lions.id
        ORDER BY sea_lions.name NULLS LAST, migrations.distance
    """).fetchall()
    with_null = [row for row in rows if None in row]
    print(f"{kind:<10} строк: {len(rows)}, с NULL: {with_null}")

natural = con.execute("SELECT * FROM sea_lions NATURAL JOIN migrations")
print("NATURAL JOIN, столбцы:", [col[0] for col in natural.description])
