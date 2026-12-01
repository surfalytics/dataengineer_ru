# Дерево решений для игры Breakout: куда двигать ракетку.
def paddle_move(ball_x, paddle_x):
    if ball_x < paddle_x:      # мяч левее ракетки?
        return "left"
    elif ball_x > paddle_x:    # мяч правее ракетки?
        return "right"
    else:
        return "stay"


paddle_x = 5
for ball_x in [2, 3, 5, 7, 8]:
    move = paddle_move(ball_x, paddle_x)
    print(f"мяч {ball_x}, ракетка {paddle_x}: {move}")
    if move == "left":
        paddle_x -= 1
    elif move == "right":
        paddle_x += 1
