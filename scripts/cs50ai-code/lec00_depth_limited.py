# Лекция 0: полный Minimax, альфа-бета и ограниченная глубина с оценочной функцией.
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
EMPTY = "." * 9

def player(b): return "X" if b.count("X") == b.count("O") else "O"
def actions(b): return [i for i, c in enumerate(b) if c == "."]
def result(b, i): return b[:i] + player(b) + b[i + 1:]
def winner(b):
    for x, y, z in LINES:
        if b[x] != "." and b[x] == b[y] == b[z]:
            return b[x]
def terminal(b): return winner(b) is not None or "." not in b
def utility(b): return {"X": 1, "O": -1, None: 0}[winner(b)]

def evaluate(b):                    # оценка незаконченной партии, от -1 до 1
    open_x = sum(all(b[i] != "O" for i in line) for line in LINES)   # линии, где X ещё может выиграть
    open_o = sum(all(b[i] != "X" for i in line) for line in LINES)
    return (open_x - open_o) / 8

nodes = 0
def value(b, depth, alpha=-2, beta=2, prune=True):
    global nodes
    nodes += 1
    if terminal(b): return utility(b)
    if depth == 0: return evaluate(b)       # лимит глубины: не доигрываем, а оцениваем
    is_max = player(b) == "X"
    v = -2 if is_max else 2
    for a in actions(b):
        w = value(result(b, a), depth - 1, alpha, beta, prune)
        if is_max:
            v = max(v, w); alpha = max(alpha, v)
        else:
            v = min(v, w); beta = min(beta, v)
        if prune and alpha >= beta:         # дальше ветку можно не смотреть
            break
    return v

for label, depth, prune in [("полный Minimax", 9, False), ("альфа-бета", 9, True),
                            ("глубина 3 + оценка", 3, True)]:
    nodes = 0
    v = value(EMPTY, depth, prune=prune)
    print(f"{label:20} значение {v:5}, узлов {nodes}")

print("оценка первого хода X при глубине 3 (клетки поля):")
vals = [value(result(EMPTY, a), 2) for a in range(9)]
for r in range(3):
    print("  ", *(f"{vals[3 * r + c]:5.2f}" for c in range(3)))
