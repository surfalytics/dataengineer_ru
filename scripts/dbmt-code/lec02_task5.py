# Задание 5: превращаем дерево выражения в SQL.
# Дерево — это вложенные кортежи Python: (оператор, параметры..., поддеревья...).
import duckdb

con = duckdb.connect()
con.execute("""
    CREATE TABLE college (cname VARCHAR, state VARCHAR, enrollment INT);
    INSERT INTO college VALUES
        ('Stanford', 'CA', 15000), ('Berkeley', 'CA', 36000), ('MIT', 'MA', 10000),
        ('Cornell', 'NY', 21000), ('Washington', 'WA', 30000);
    CREATE TABLE student (sid INT, sname VARCHAR, gpa DOUBLE);
    INSERT INTO student VALUES
        (123, 'Amy', 3.9), (234, 'Bob', 3.6), (345, 'Craig', 3.5),
        (456, 'Doris', 3.7), (567, 'Washington', 3.7), (789, 'Gary', 3.4);
    CREATE TABLE apply (sid INT, cname VARCHAR, major VARCHAR, decision VARCHAR);
    INSERT INTO apply VALUES
        (123, 'Stanford', 'CS', 'Y'), (123, 'Berkeley', 'CS', 'Y'), (123, 'Cornell', 'EE', 'N'),
        (234, 'Berkeley', 'biology', 'N'), (345, 'Cornell', 'CS', 'Y'),
        (345, 'Cornell', 'bioengineering', 'Y'), (456, 'Stanford', 'CS', 'Y');
""")


def to_sql(node):
    op = node[0]
    if op == "rel":      # лист дерева: имя отношения
        return f"SELECT * FROM {node[1]}"
    if op == "select":   # σ: условие, поддерево
        return f"SELECT * FROM ({to_sql(node[2])}) WHERE {node[1]}"
    if op == "project":  # π: список атрибутов, поддерево (DISTINCT: в алгебре нет дубликатов)
        return f"SELECT DISTINCT {', '.join(node[1])} FROM ({to_sql(node[2])})"
    if op == "rename":   # ρ: новое имя и новые атрибуты, поддерево
        return f"SELECT * FROM ({to_sql(node[3])}) AS {node[1]}({', '.join(node[2])})"
    if op == "join":     # естественное соединение
        return f"SELECT * FROM ({to_sql(node[1])}) NATURAL JOIN ({to_sql(node[2])})"
    if op == "union":
        return f"({to_sql(node[1])}) UNION ({to_sql(node[2])})"
    if op == "diff":
        return f"({to_sql(node[1])}) EXCEPT ({to_sql(node[2])})"
    raise ValueError(f"неизвестный оператор: {op}")


def run(tree):
    return sorted(con.execute(to_sql(tree)).fetchall())


# GPA студентов, которые подали заявку на CS в Калифорнии (дерево с лекции)
gpa_tree = ("project", ["gpa"],
            ("select", "state = 'CA' AND major = 'CS'",
             ("join", ("join", ("rel", "college"), ("rel", "apply")), ("rel", "student"))))
print("GPA:", run(gpa_tree))

# Пары колледжей одного штата: два переименования, соединение по общему атрибуту s
pairs_tree = ("project", ["n1", "n2"],
              ("select", "n1 < n2",
               ("join",
                ("rename", "C1", ["n1", "s", "e1"], ("rel", "college")),
                ("rename", "C2", ["n2", "s", "e2"], ("rel", "college")))))
print("пары:", run(pairs_tree))
