"""Глава 4: playbook ByteEats в миниатюре. Заказ, кадры, признаки, QA по эталону, embeddings, поиск."""
import json

import numpy as np
from PIL import Image, ImageDraw
from sklearn.decomposition import PCA

PROTOS = {"background": (190, 200, 215), "bowl": (60, 60, 70), "rice": (245, 245, 240),
          "salmon": (250, 128, 80), "sauce": (110, 70, 40), "edamame": (90, 170, 70)}
NAMES = list(PROTOS)


def bowl(rice=True, salmon=True, sauce=True, edamame=False, dx=0):
    img = Image.new("RGB", (96, 96), PROTOS["background"])
    d = ImageDraw.Draw(img)
    d.ellipse((6, 6, 90, 90), fill=PROTOS["bowl"])
    if rice:
        d.ellipse((16, 16, 80, 80), fill=PROTOS["rice"])
    if salmon:
        d.ellipse((22 + dx, 28, 50 + dx, 56), fill=PROTOS["salmon"])
    if sauce:
        d.ellipse((54, 50, 70, 66), fill=PROTOS["sauce"])
    if edamame:
        d.ellipse((50 - dx, 22, 70 - dx, 42), fill=PROTOS["edamame"])
    return img


def fractions(img):
    """Доля пикселей, ближайших к цвету каждого ингредиента."""
    px = np.asarray(img, dtype=float).reshape(-1, 3)
    dist = np.stack([np.linalg.norm(px - np.array(c), axis=1) for c in PROTOS.values()])
    return np.bincount(dist.argmin(axis=0), minlength=len(NAMES)) / len(px)


def histogram(img):
    h, _ = np.histogramdd(np.asarray(img).reshape(-1, 3), bins=(4, 4, 4), range=[(0, 256)] * 3)
    return (h / h.sum()).ravel()


def qa_score(ref, img):
    hist_corr = max(float(np.corrcoef(histogram(ref), histogram(img))[0, 1]), 0.0)
    f_ref, f_img = fractions(ref), fractions(img)
    ing = [NAMES.index(n) for n in ("rice", "salmon", "sauce")]  # доля каждого ингредиента от эталона
    feature_score = float(np.mean(np.minimum(f_img[ing], f_ref[ing]) / f_ref[ing]))
    return round(100 * (0.4 * hist_corr + 0.6 * feature_score), 1)


# Шаг 1-2: заказ приходит как JSON, робот пишет лог действий
order = {"order_id": "ORD1001", "item": "Salmon Poke Bowl", "customer_id": "CUST7890"}
print(json.dumps(order))
robot_log = [("initialize_robot", 0.5), ("grab_knife", 1.2), ("finalize_bowl", 1.3)]
print("robot actions:", len(robot_log), "total", round(sum(t for _, t in robot_log), 1), "s")

# Шаг 3: кадры видео сборки, ингредиенты находим по цвету
frames = [bowl(False, False, False), bowl(True, False, False), bowl(True, True, False), bowl()]
REQUIRED = {"rice", "salmon", "sauce"}


def detected(img):
    f = fractions(img)
    return {n for n, v in zip(NAMES, f) if n in REQUIRED | {"edamame"} and v > 0.01}


for i, fr in enumerate(frames):
    print(f"frame {i}:", sorted(detected(fr)))
print("ready for pickup:", REQUIRED <= detected(frames[-1]),
      "| broken run:", REQUIRED <= detected(bowl(salmon=False)))

# Шаг 4: QA, сравнение с эталоном
ref = bowl()
prepared = bowl(dx=3)
broken = bowl(salmon=False, sauce=False)
for name, img in [("prepared", prepared), ("broken", broken)]:
    score = qa_score(ref, img)
    print(f"QA {name}: {score}% ->", "PASSED" if score > 70 else "REVIEW")

# Шаги 5-6: embeddings (гистограмма + PCA) и поиск похожих
catalog = {"Reference Bowl": ref, "miso salmon bowl": bowl(dx=4, sauce=False),
           "salmon edamame bowl": bowl(edamame=True, dx=6), "plain rice bowl": bowl(salmon=False, sauce=False),
           "empty bowl": bowl(False, False, False)}
hists = np.stack([histogram(i) for i in catalog.values()])
emb = PCA(n_components=3, random_state=0).fit_transform(hists)
print("embedding dim:", emb.shape[1])
unit = emb / np.linalg.norm(emb, axis=1, keepdims=True)
sims = unit @ unit[0]
print("Most similar to Reference Bowl:")
for rank, i in enumerate(np.argsort(-sims)[:3], 1):
    print(f"{rank}. {list(catalog)[i]} (similarity: {sims[i]:.4f})")
