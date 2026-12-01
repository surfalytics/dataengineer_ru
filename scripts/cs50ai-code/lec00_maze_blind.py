# Лекция 0: поиск в глубину и в ширину на лабиринте. A - старт, B - цель, # - стена.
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

Node = namedtuple("Node", "state parent")      # узел: состояние и родитель

def neighbors(state):
    r, c = state
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:   # вверх, вниз, влево, вправо
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
            yield (nr, nc)

def solve(use_stack):
    frontier = [Node(start, None)]
    in_frontier = {start}
    explored = set()
    while frontier:
        node = frontier.pop() if use_stack else frontier.pop(0)   # стек или очередь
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
                frontier.append(Node(s, node))
                in_frontier.add(s)
    return None, explored

def draw(path, explored):                      # * путь, + разобрано, но не на пути
    for r in range(rows):
        print("".join(grid[r][c] if (r, c) in (start, goal) or grid[r][c] == "#"
                      else "*" if (r, c) in path
                      else "+" if (r, c) in explored else "."
                      for c in range(cols)))

for name, use_stack in [("DFS", True), ("BFS", False)]:
    path, explored = solve(use_stack)
    print(f"{name}: шагов в пути {len(path) - 1}, разобрано состояний {len(explored)}")
    draw(path, explored)
