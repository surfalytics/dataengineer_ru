# Лекция 0: общий цикл поиска. Меняется только то, какой узел берём из frontier.
graph = {"A": ["B"], "B": ["C", "D"], "C": ["E"], "D": ["F"], "E": [], "F": []}

def search(start, goal, use_stack):
    frontier = [(start, None)]            # узел = (состояние, родитель)
    explored = []                         # в каком порядке разбирали состояния
    while frontier:
        node = frontier.pop() if use_stack else frontier.pop(0)
        state = node[0]
        if state == goal:
            path = []
            while node:                   # идём по родителям назад до старта
                path.append(node[0])
                node = node[1]
            return path[::-1], explored + [state]
        explored.append(state)
        seen = [s for s, _ in frontier] + explored
        for nxt in graph[state]:
            if nxt not in seen:           # не берём то, что уже в frontier или разобрано
                frontier.append((nxt, node))
    return None, explored

for name, use_stack in [("DFS (стек)", True), ("BFS (очередь)", False)]:
    path, order = search("A", "E", use_stack)
    print(f"{name}: порядок {' '.join(order)} | путь {' -> '.join(path)}")

# Теперь добавим стрелку B -> A и уберём explored: поиск ходит по кругу.
graph["B"] = ["C", "D", "A"]
frontier, trace = ["A"], []
for _ in range(8):                        # ограничим число шагов, иначе цикл бесконечный
    state = frontier.pop()
    trace.append(state)
    frontier += graph[state]
print("без explored:", " ".join(trace), "...")
path, order = search("A", "E", True)
print("с explored:  ", " ".join(order), "| путь", " -> ".join(path))
