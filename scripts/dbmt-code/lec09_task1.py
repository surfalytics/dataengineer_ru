# Ключ отношения для ассоциации зависит от кратности (duckdb)
import duckdb


def association_keys(left_mult, right_mult):
    """Кратность слева: со сколькими объектами слева связан один объект справа.
    Если слева 0..1 или 1..1, то ключ ассоциации - ключ правой стороны (k2).
    Если справа 0..1 или 1..1, то ключ ассоциации - ключ левой стороны (k1).
    Если нет ни того, ни другого, ключ - оба атрибута вместе."""
    keys = []
    if left_mult in ("0..1", "1..1"):
        keys.append(["k2"])
    if right_mult in ("0..1", "1..1"):
        keys.append(["k1"])
    return keys or [["k1", "k2"]]


cases = [("*", "*"), ("0..1", "*"), ("*", "1..1"), ("1..1", "1..1")]
rows = [(1, 10), (1, 11), (2, 10), (1, 10)]

for left, right in cases:
    con = duckdb.connect()
    keys = association_keys(left, right)
    parts = ["k1 INTEGER", "k2 INTEGER", "PRIMARY KEY (%s)" % ", ".join(keys[0])]
    parts += ["UNIQUE (%s)" % ", ".join(k) for k in keys[1:]]
    con.execute("CREATE TABLE a (%s)" % ", ".join(parts))
    result = []
    for row in rows:
        try:
            con.execute("INSERT INTO a VALUES (?, ?)", row)
            result.append("да")
        except duckdb.ConstraintException:
            result.append("нет")
    key_text = " и ".join("+".join(k) for k in keys)
    print(f"слева {left:4} справа {right:4} ключ: {key_text:6} принято: {' '.join(result)}")
