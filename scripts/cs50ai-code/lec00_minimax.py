# Лекция 0: Minimax для крестиков-ноликов. Доска - строка из 9 символов: X, O или точка.
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

def player(board):                  # чей ход: X ходит первым
    return "X" if board.count("X") == board.count("O") else "O"

def actions(board):                 # свободные клетки
    return [i for i, c in enumerate(board) if c == "."]

def result(board, i):               # доска после хода в клетку i
    return board[:i] + player(board) + board[i + 1:]

def winner(board):
    for a, b, c in LINES:
        if board[a] != "." and board[a] == board[b] == board[c]:
            return board[a]
    return None

def terminal(board):                # игра кончилась: кто-то выиграл или нет свободных клеток
    return winner(board) is not None or "." not in board

def utility(board):                 # X выиграл: 1, O выиграл: -1, ничья: 0
    return {"X": 1, "O": -1, None: 0}[winner(board)]

calls = 0
def max_value(board):
    global calls
    calls += 1
    if terminal(board):
        return utility(board)
    v = float("-inf")
    for a in actions(board):
        v = max(v, min_value(result(board, a)))
    return v

def min_value(board):
    global calls
    calls += 1
    if terminal(board):
        return utility(board)
    v = float("inf")
    for a in actions(board):
        v = min(v, max_value(result(board, a)))
    return v

# Позиция из разбора: ходит O, свободны клетки 6 и 8
#   X O X
#   O O X
#   . X .
board = "XOXOOX.X."
print("ходит:", player(board), "| свободно:", actions(board))
for a in actions(board):
    print(f"  O ходит в клетку {a}: значение {max_value(result(board, a))}")

# Пустая доска: значение при игре обеих сторон без ошибок
calls = 0
print("значение пустой доски:", max_value("." * 9), "| вызовов:", calls)

def count_games(board):
    if terminal(board):
        return 1
    return sum(count_games(result(board, a)) for a in actions(board))

print("всего партий:", count_games("." * 9))
