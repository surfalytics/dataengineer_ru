"""Скрытая марковская модель: погода скрыта, видим только зонты. Фильтрация, сглаживание, Viterbi."""
import numpy as np

S = ["sun", "rain"]
O = ["umbrella", "no umbrella"]
start = np.array([0.5, 0.5])
T = np.array([[0.8, 0.2], [0.3, 0.7]])     # модель переходов
E = np.array([[0.2, 0.8], [0.9, 0.1]])     # модель датчика: строка = состояние, столбец = наблюдение
obs = ["umbrella", "umbrella", "no umbrella", "umbrella", "umbrella",
       "umbrella", "umbrella", "no umbrella", "no umbrella"]
idx = [O.index(o) for o in obs]


def forward(idx):
    """Фильтрация: P(состояние в день t | наблюдения с первого дня по t)."""
    a = start * E[:, idx[0]]
    out = [a / a.sum()]
    for o in idx[1:]:
        a = (out[-1] @ T) * E[:, o]
        out.append(a / a.sum())
    return np.array(out)


def backward(idx):
    """Сообщения «из будущего» для сглаживания."""
    out = [np.ones(2)]
    for o in reversed(idx[1:]):
        b = T @ (E[:, o] * out[0])
        out.insert(0, b / b.sum())
    return np.array(out)


def viterbi(idx):
    """Самая вероятная цепочка состояний целиком."""
    score = np.log(start) + np.log(E[:, idx[0]])
    back = []
    for o in idx[1:]:
        cand = score[:, None] + np.log(T)          # cand[i, j]: пришли из i в j
        back.append(cand.argmax(axis=0))
        score = cand.max(axis=0) + np.log(E[:, o])
    path = [int(score.argmax())]
    for b in reversed(back):
        path.append(int(b[path[-1]]))
    return [S[i] for i in reversed(path)]


alpha = forward(idx)
smooth = alpha * backward(idx)
smooth /= smooth.sum(axis=1, keepdims=True)
path = viterbi(idx)

print("день  наблюдение    P(rain) фильтрация  P(rain) сглаживание  по сглаживанию  Viterbi")
for t, o in enumerate(obs):
    day_best = S[int(smooth[t].argmax())]
    print(f"{t + 1:>3}   {o:<12} {alpha[t, 1]:>10.3f} {smooth[t, 1]:>20.3f} {day_best:>14} {path[t]:>10}")

print("\nпрогноз на завтра P(rain) =", round(float((alpha[-1] @ T)[1]), 3))
