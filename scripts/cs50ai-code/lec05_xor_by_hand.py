# XOR из двух слоёв, веса подобраны руками: скрытые нейроны считают OR и AND.
def step(z):
    return 1 if z >= 0 else 0


def network(x1, x2):
    h_or = step(-1 + x1 + x2)       # скрытый нейрон 1: OR
    h_and = step(-2 + x1 + x2)      # скрытый нейрон 2: AND
    return h_or, h_and, step(-0.5 + h_or - h_and)   # выход: «OR, но не AND»


print("x1 x2  OR AND  выход")
for x1 in (0, 1):
    for x2 in (0, 1):
        h_or, h_and, out = network(x1, x2)
        print(f" {x1}  {x2}   {h_or}   {h_and}     {out}")
