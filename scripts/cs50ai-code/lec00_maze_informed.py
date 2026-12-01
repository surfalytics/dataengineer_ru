# Лекция 0: BFS, жадный поиск и A* на том же лабиринте. Различаются только ключом выбора из frontier.
from collections import namedtuple

MAZE = """
.#.#.#....#B
..##...#..#.
.#..........
###......###
.....#..#...
...#...#....
A.#..#...##.
"""
grid = MAZE.strip().split("\n")
rows, cols = len(grid), len(grid[0])
for r, line in enumerate(grid):
    for c, ch in enumerate(line):
        if ch == "A": start = (r, c)
        if ch == "B": goal = (r, c)

Node = namedtuple("Node", "state parent g")    # g - число шагов от старта

def neighbors(state):
    r, c = state
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
            yield (nr, nc)

def h(state):                                  # манхэттенское расстояние до цели
    return abs(state[0] - goal[0]) + abs(state[1] - goal[1])

def solve(key):
    frontier = [Node(start, None, 0)]
    in_frontier = {start}
    explored = set()
    while frontier:
        node = min(frontier, key=key)          # берём узел с наименьшим ключом
        frontier.remove(node)
        in_frontier.discard(node.state)
        if node.state == goal:
            path = []
            while node:
                path.append(node.state)
                node = node.parent
            return path[::-1], explored
        explored.add(node.state)
        for s in neighbors(node.state):
            if s not in explored and s not in in_frontier:
                frontier.append(Node(s, node, node.g + 1))
                in_frontier.add(s)

strategies = {
    "BFS, ключ g":           lambda n: n.g,
    "жадный, ключ h":        lambda n: h(n.state),
    "A*, ключ g + h":        lambda n: n.g + h(n.state),
}
for name, key in strategies.items():
    path, explored = solve(key)
    print(f"{name:16} шагов в пути {len(path) - 1}, разобрано состояний {len(explored)}")
    if name.startswith(("жадный", "A*")):
        for r in range(rows):
            print("  " + "".join(grid[r][c] if (r, c) in (start, goal) or grid[r][c] == "#"
                                  else "*" if (r, c) in path
                                  else "+" if (r, c) in explored else "."
                                  for c in range(cols)))
