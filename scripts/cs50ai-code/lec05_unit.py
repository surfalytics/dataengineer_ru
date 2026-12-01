# Один нейрон со ступенчатой функцией: OR и AND.


def step(z):
    return 1 if z >= 0 else 0


def unit(x1, x2, w1, w2, w0):
    # сумма входов с весами плюс смещение w0, затем функция активации
    return step(w0 + w1 * x1 + w2 * x2)


inputs = [(0, 0), (0, 1), (1, 0), (1, 1)]

for name, w0 in [("OR", -1), ("AND", -2)]:
    print(f"{name}: w1=1, w2=1, w0={w0}")
    for x1, x2 in inputs:
        z = w0 + 1 * x1 + 1 * x2
        print(f"  x1={x1} x2={x2}  сумма={z:2d}  выход={step(z)}")
