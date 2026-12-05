"""Глава 4: читаем план запроса. EXPLAIN через Python-клиент, из плана оставляем только операторы."""
import re
import trino

OPERATOR = re.compile(r"^((?:[ │]*[├└]─ )|(?: {4}))(\w+(?:\[.*)?)$")
KEEP = re.compile(r"Fragment|Join\[|TopN|Aggregate\[|Sort\[|Limit\[|Scan|RemoteSource")


def plan(sql, props=None, kind="DISTRIBUTED"):
    conn = trino.dbapi.connect(host="localhost", port=8086, user="demo",
                               session_properties=props or {})
    cur = conn.cursor()
    cur.execute(f"EXPLAIN (TYPE {kind}) {sql}")
    out, stack = [], []
    for line in cur.fetchall()[0][0].splitlines():
        if line.startswith("Fragment"):
            out.append(line)
            stack = []
            continue
        m = OPERATOR.match(line)
        if not m:
            continue                                   # Layout, Estimates и прочие детали
        col, text = len(m.group(1)), m.group(2)
        while stack and stack[-1][0] >= col:           # поднимаемся к родителю
            stack.pop()
        keep = bool(KEEP.search(text))
        stack.append((col, keep))
        if keep:
            text = re.sub(r"#df_\d+", "#df", text.rstrip())   # номера фильтров меняются
            text = re.sub(r"\[(?:criteria|table|type|count|keys)\s*=\s*", "[", text)
            out.append("  " * sum(k for _, k in stack) + text)
    return "\n".join(out)


FOUR = """SELECT n.name AS nation_name, avg(l.extendedprice) AS avg_price
FROM tpch.tiny.nation n, tpch.tiny.orders o, tpch.tiny.customer c, tpch.tiny.lineitem l
WHERE n.nationkey = c.nationkey AND c.custkey = o.custkey AND o.orderkey = l.orderkey
GROUP BY n.nationkey, n.name"""

print("== 1. Стадии простого запроса")
print(plan("""SELECT n.regionkey, count(*) FROM tpch.tiny.customer c
JOIN tpch.tiny.nation n ON c.nationkey = n.nationkey GROUP BY n.regionkey"""))

print("\n== 2. TopN вместо Sort + Limit")
print(plan("SELECT name FROM tpch.tiny.customer ORDER BY acctbal DESC LIMIT 5"))

print("\n== 3. Порядок join: join_reordering_strategy = NONE")
print(plan(FOUR, {"join_reordering_strategy": "NONE"}))

print("\n== 4. Порядок join: join_reordering_strategy = AUTOMATIC")
print(plan(FOUR, {"join_reordering_strategy": "AUTOMATIC"}))

JOIN = ("SELECT count(*) FROM tpch.tiny.orders o JOIN tpch.tiny.customer c "
        "ON o.custkey = c.custkey")
for mode in ("BROADCAST", "PARTITIONED"):
    print(f"\n== 5. join_distribution_type = {mode}")
    print(plan(JOIN, {"join_distribution_type": mode}))
