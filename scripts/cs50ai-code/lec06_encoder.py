# Encoder на RNN: скрытое состояние всегда одного размера, сколько бы слов ни было.
import numpy as np

rng = np.random.default_rng(1)
SIZE = 4                                   # размер вектора слова и скрытого состояния
W_x = rng.normal(0, 0.5, (SIZE, SIZE))
W_h = rng.normal(0, 0.5, (SIZE, SIZE))
embedding = {}


def encode(sentence):
    """Читаем слова по одному. Новое состояние = f(слово, прошлое состояние)."""
    h = np.zeros(SIZE)
    states = []
    for w in sentence.split():
        x = embedding.setdefault(w, rng.normal(0, 1, SIZE))
        h = np.tanh(W_x @ x + W_h @ h)     # без прошлого состояния шаг не сделать
        states.append(h)
    return states


for s in ["what is the capital of Massachusetts",
          "what is the capital of Massachusetts and what is its largest city"]:
    states = encode(s)
    print(f"слов: {len(s.split()):2d}, состояний: {len(states):2d}, "
          f"размер последнего: {states[-1].shape}")
print("последнее состояние:", np.round(states[-1], 2))
