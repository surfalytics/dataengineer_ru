# Minimax для крестиков-ноликов. Доска: строка из 9 символов, "." значит пусто.
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
visited = 0  # сколько позиций просмотрел minimax


def winner(board):
    for a, b, c in LINES:
        if board[a] != "." and board[a] == board[b] == board[c]:
            return board[a]
    return None


def minimax(board, player):
    """Значение доски: +1 выигрывает X, -1 выигрывает O, 0 ничья."""
    global visited
    visited += 1
    w = winner(board)
    if w:
        return 1 if w == "X" else -1
    if "." not in board:
        return 0
    other = "O" if player == "X" else "X"
    values = [minimax(board[:i] + player + board[i + 1:], other)
              for i in range(9) if board[i] == "."]
    return max(values) if player == "X" else min(values)


def count_games(board, player):
    """Сколько разных партий можно сыграть из этой позиции."""
    if winner(board) or "." not in board:
        return 1
    other = "O" if player == "X" else "X"
    return sum(count_games(board[:i] + player + board[i + 1:], other)
               for i in range(9) if board[i] == ".")


# Наша доска: ходит O, свободны две клетки (6 и 8)
board = "XXOOXX.O."
for i in range(9):
    if board[i] == ".":
        print(f"O ходит в клетку {i}: значение {minimax(board[:i] + 'O' + board[i + 1:], 'X')}")

empty = "........."
print("пустая доска, значение:", minimax(empty, "X"))
print("позиций просмотрено:", visited)
print("всего партий:", count_games(empty, "X"))
