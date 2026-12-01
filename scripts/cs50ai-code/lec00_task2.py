# Задача 2: A* с весом w. Ключ выбора: g + w * h. Что будет, если эвристику завысить?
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
start, goal = (rows - 1, 0), (0, cols - 1)

def h(s):                                  # манхэттенское расстояние до цели
    return abs(s[0] - goal[0]) + abs(s[1] - goal[1])

def solve(w):
    frontier = [(start, 0)]                # (состояние, g)
    best_g = {start: 0}
    explored = set()
    while frontier:
        state, g = min(frontier, key=lambda n: n[1] + w * h(n[0]))
        frontier.remove((state, g))
        if state == goal:
            return g, len(explored)
        explored.add(state)
        r, c = state
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nxt = (r + dr, c + dc)
            if (0 <= nxt[0] < rows and 0 <= nxt[1] < cols and grid[nxt[0]][nxt[1]] != "#"
                    and nxt not in explored and nxt not in best_g):
                best_g[nxt] = g + 1
                frontier.append((nxt, g + 1))

for w in [0, 1, 2, 5]:
    steps, n = solve(w)
    print(f"w={w}: шагов в пути {steps}, разобрано состояний {n}")
