"""Мини feature store StreamBuy: три encoder'а, нормализация, кросс-модальный поиск.
Encoder'ы учебные: случайная проекция вместо ResNet18 и MiniLM, модели скачивать не нужно."""
import hashlib

import numpy as np
from PIL import Image, ImageDraw

IMG_DIM, TXT_DIM = 64, 48
rng = np.random.default_rng(0)
PROJ = rng.normal(size=(8 * 8 * 3, IMG_DIM))  # «backbone» картинок: общий для image и video


def unit(v):
    return v / np.linalg.norm(v)


def make_photo(kind, color, seed, size=1.0):
    """Синтетическое фото товара 64x64: форма зависит от товара, цвет от варианта."""
    r = np.random.default_rng(seed)
    img = Image.new("RGB", (64, 64), (60, 60, 60))
    d = ImageDraw.Draw(img)
    if kind == "sneaker":
        d.ellipse((8, 30, 56, 50) if size == 1.0 else (14, 26, 52, 52), fill=color)
    elif kind == "mug":
        d.rectangle((20, 14, 44, 50), fill=color)
        d.rectangle((44, 22, 52, 40), fill=color)
    else:  # laptop
        d.rectangle((6, 14, 58, 42), fill=color)
        d.rectangle((2, 44, 62, 50), fill=color)
    noise = r.normal(0, 4, (64, 64, 3))
    return Image.fromarray((np.asarray(img) + noise).clip(0, 255).astype("uint8"))


def encode_image(img):
    x = np.asarray(img.resize((8, 8)), dtype=float) / 255 - 0.5
    return unit(x.reshape(-1) @ PROJ)  # единичная длина: cosine = скалярное произведение


def encode_video(frames):
    """8 кадров с равным шагом -> encoder картинок -> среднее -> нормализация."""
    idx = np.linspace(0, len(frames) - 1, 8).astype(int)
    return unit(np.mean([encode_image(frames[i]) for i in idx], axis=0))


def token_vec(token):
    seed = int(hashlib.md5(token.encode()).hexdigest()[:8], 16)
    return np.random.default_rng(seed).normal(size=TXT_DIM)


def encode_text(text):
    words = [w.strip(".,!").lower() for w in text.split()]
    return unit(sum(token_vec(w) for w in words))


def cosine(a, b):
    if a.shape != b.shape:
        raise ValueError(f"разные пространства: {a.shape[0]} и {b.shape[0]} измерений")
    return float(a @ b)


photos = {"sneaker_a": make_photo("sneaker", (200, 40, 40), 1),
          "sneaker_b": make_photo("sneaker", (150, 90, 60), 2, size=0.8),
          "mug": make_photo("mug", (240, 240, 240), 3),
          "laptop": make_photo("laptop", (30, 120, 220), 4)}
img = {k: encode_image(v) for k, v in photos.items()}

# «Видео» кроссовка A: 24 кадра, яркость плавает
frames = [Image.fromarray((np.roll(np.asarray(photos["sneaker_a"]), (t % 6 - 3) * 3, axis=1) * (0.8 + 0.4 * np.sin(t / 3))).clip(0, 255).astype("uint8"))
          for t in range(24)]
vid = encode_video(frames)

print("размерности:", img["mug"].shape[0], "(image)", vid.shape[0], "(video)", encode_text("great battery").shape[0], "(text)")
print("длина вектора:", round(float(np.linalg.norm(img["mug"])), 3))
print("кроссовок A и кроссовок B:", round(cosine(img["sneaker_a"], img["sneaker_b"]), 2))
print("кроссовок A и ноутбук:   ", round(cosine(img["sneaker_a"], img["laptop"]), 2))
print("фото A и видео A (image-video):", round(cosine(img["sneaker_a"], vid), 2))

pairs = [cosine(img[a], img[b]) for i, a in enumerate(img) for b in list(img)[i + 1:]]
print("средняя похожесть пар картинок:", round(float(np.mean(pairs)), 2), "(выше 0,9 = плохо)")
stds = np.std(np.stack(list(img.values())), axis=0)
print("разброс по измерениям: min", round(float(stds.min()), 3), "max", round(float(stds.max()), 3))

r1, r2 = encode_text("great battery life"), encode_text("battery lasts forever")
r3 = encode_text("very comfortable shoes")
print("отзывы про батарею:", round(cosine(r1, r2), 2), "| батарея и обувь:", round(cosine(r1, r3), 2))
try:
    cosine(img["mug"], r1)
except ValueError as e:
    print("image и text:", e)
