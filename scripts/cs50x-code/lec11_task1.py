# Задача 1: minimax для игры «палочки».
# На столе n палочек. За ход берём 1 или 2. Кто взял последнюю, тот выиграл.
def can_win(n):
    """True, если игрок, чей ход, выигрывает при лучшей игре обоих."""
    if n == 0:
        return False          # палочек нет: последнюю взял соперник
    moves = [m for m in (1, 2) if m <= n]
    return any(not can_win(n - m) for m in moves)


def best_move(n):
    for m in (1, 2):
        if m <= n and not can_win(n - m):
            return m
    return 1                  # выигрыша нет: берём любую


for n in range(1, 8):
    print(f"палочек {n}: {'выигрываем' if can_win(n) else 'проигрываем'}, ход {best_move(n)}")
