"""Глава 6: мини-граф инцидентов. Правило RELATED_TO (72 часа) и обход на 2 шага от аварии."""
from collections import deque

incidents = [  # (id, актив, час от начала месяца, что случилось)
    ("INC1", "A3", 100, "потеря пакетов"), ("INC2", "A3", 140, "сбой прошивки"),
    ("INC3", "A4", 150, "потеря пакетов"), ("INC4", "A3", 300, "ошибка антенны"),
    ("INC5", "B7", 310, "обрыв питания"),
]
edges = [("INC1", "AFFECTS", "A3"), ("INC2", "AFFECTS", "A3"), ("INC3", "AFFECTS", "A4"),
         ("INC4", "AFFECTS", "A3"), ("INC5", "AFFECTS", "B7"), ("A3", "ADJACENT_TO", "A4"),
         ("INC2", "RESOLVED_BY", "Tech_124"), ("INC4", "HAS_IMAGE", "drone_A3.jpg"),
         ("A3", "LOCATED_IN", "Zone 14"), ("A4", "LOCATED_IN", "Zone 14"), ("B7", "LOCATED_IN", "Zone 11")]

# Правило из плейбука: инциденты на одном активе в пределах 72 часов связаны ребром RELATED_TO
for a in incidents:
    for b in incidents:
        if a[0] < b[0] and a[1] == b[1] and b[2] - a[2] <= 72:
            edges.append((a[0], "RELATED_TO", b[0]))

adj = {}
for s, rel, d in edges:  # ходим по рёбрам в обе стороны, но помним тип и направление
    adj.setdefault(s, []).append((rel, d, "->"))
    adj.setdefault(d, []).append((rel, s, "<-"))


def traverse(start, hops):
    seen, found, queue = {start}, [], deque([(start, 0)])
    while queue:
        node, depth = queue.popleft()
        if depth == hops:
            continue
        for rel, nxt, arrow in sorted(adj.get(node, [])):
            if nxt not in seen:
                seen.add(nxt)
                found.append((depth + 1, node, arrow, rel, nxt))
                queue.append((nxt, depth + 1))
    return found


print("RELATED_TO:", [e for e in edges if e[1] == "RELATED_TO"])
for depth, node, arrow, rel, nxt in traverse("INC1", 2):
    print(f"шаг {depth}: {node} {arrow}{rel}{arrow} {nxt}")
