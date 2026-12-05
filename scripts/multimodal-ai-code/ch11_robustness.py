"""Робустность: выбросы в пространстве embedding (отравление данных) и окклюзия кадра."""
import numpy as np
from PIL import Image, ImageDraw

rng = np.random.default_rng(5)
emb = np.vstack([rng.normal(0, 1, (200, 16)), rng.normal(0, 1, (5, 16)) + 6])  # последние 5 подложные
dist = np.linalg.norm(emb - np.median(emb, axis=0), axis=1)
print("подозрительные строки:", np.flatnonzero(dist > 2 * np.median(dist)).tolist())


def corridor(box=None):
    img = Image.new("L", (100, 60), 40)  # тёмные стены
    draw = ImageDraw.Draw(img)
    draw.rectangle([20, 0, 79, 59], fill=200)  # светлый пол: 60 пикселей
    if box:
        draw.rectangle([box[0], 0, box[1], 59], fill=40)  # закрываем часть пола
    return img


def span(img):  # ширина коридора: от самого левого до самого правого светлого пикселя
    xs = np.flatnonzero(np.asarray(img)[30] > 120)
    return int(xs.max() - xs.min() + 1)


base = span(corridor())
for name, box in [("без помехи", None), ("помеха в центре, 30%", (41, 58)), ("помеха у края, 30%", (20, 37))]:
    print(f"{name:22} ширина {span(corridor(box)):2d}/{base}  robustness {span(corridor(box)) / base:.2f}")
