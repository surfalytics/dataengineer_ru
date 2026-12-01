# Рекуррентный шаг: одни и те же веса читают последовательность и несут состояние.
import numpy as np

rng = np.random.default_rng(4)
Wx = rng.normal(0, 1, (4, 3))   # вход (3 числа) -> состояние (4 числа)
Wh = rng.normal(0, 1, (4, 4))   # прошлое состояние -> новое состояние
b = np.zeros(4)

words = {"фильм": [1, 0, 0], "очень": [0, 1, 0], "хороший": [0, 0, 1], "не": [1, 1, 0]}


def run(sentence, show=False):
    h = np.zeros(4)                       # состояние в начале: пусто
    for t, w in enumerate(sentence, 1):
        h = np.tanh(Wx @ np.array(words[w], float) + Wh @ h + b)
        if show:
            print(f"  шаг {t} ({w}): состояние={np.round(h, 2)}")
    return h


a = ["фильм", "не", "хороший"]
c = ["не", "фильм", "хороший"]
print("Читаем:", " ".join(a))
ha = run(a, show=True)
hc = run(c)
print("те же слова, другой порядок, состояние:", np.round(hc, 2))
print("состояния разные:", not np.allclose(ha, hc))

short = run(["хороший", "фильм"])
long = run(["фильм", "очень", "очень", "очень", "хороший"])
print("длина 2 ->", short.shape, "; длина 5 ->", long.shape, "(размер состояния один и тот же)")
