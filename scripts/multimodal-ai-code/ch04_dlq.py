"""Глава 4: проверка по modality и dead letter queue (DLQ) с кодом причины."""
import numpy as np
from PIL import Image

rng = np.random.default_rng(4)
MIN_SIDE, MIN_EDGE, MAX_NOISE = 640, 0.02, 0.4
min_conf = 0.60


def make_image(w, h, sharp):
    if sharp:  # блоки случайной яркости: много границ
        blocks = rng.integers(0, 256, (h // 16, w // 16)).astype("uint8")
        pixels = np.kron(blocks, np.ones((16, 16), dtype="uint8"))
    else:  # плавный градиент: размытый кадр
        pixels = np.tile(np.linspace(80, 120, w), (h, 1)).astype("uint8")
    return Image.fromarray(pixels, "L")


def check_image(img):
    w, h = img.size
    if min(w, h) < MIN_SIDE:
        return f"resolution below {MIN_SIDE}px"
    edge = float((np.abs(np.diff(np.asarray(img, dtype=int), axis=1)) > 30).mean())
    if edge < MIN_EDGE:
        return f"edge density {edge:.3f} below {MIN_EDGE}"


def check_text(text):
    letters = [c for c in text if c.isalpha()]
    if not letters or sum(c.isascii() for c in letters) / len(letters) < 0.8:
        return "language mismatch"


def check_audio(a):
    if a["confidence"] < min_conf:
        return "low confidence transcription"
    if a["noise"] > MAX_NOISE:
        return f"noise ratio above {MAX_NOISE}"


def check_sensor(s):
    if not -20 <= s["temp_c"] <= 260:
        return "out of operational bounds"


CHECKS = {"image": check_image, "text": check_text, "audio": check_audio, "sensor": check_sensor}
items = [
    ("img-01", "image", make_image(640, 640, True)),
    ("img-02", "image", make_image(320, 240, True)),
    ("img-03", "image", make_image(640, 640, False)),
    ("txt-01", "text", "Cold ramen, terrible!"),
    ("txt-02", "text", "Суп был совсем холодный"),
    ("aud-01", "audio", {"confidence": 0.91, "noise": 0.10}),
    ("aud-02", "audio", {"confidence": 0.55, "noise": 0.20}),
    ("aud-03", "audio", {"confidence": 0.30, "noise": 0.50}),
    ("sen-01", "sensor", {"temp_c": 176.0}),
    ("sen-02", "sensor", {"temp_c": 999.0}),
]

passed, dlq = [], {m: [] for m in CHECKS}  # DLQ разделена по modality
for item_id, modality, payload in items:
    reason = CHECKS[modality](payload)
    if reason is None:
        passed.append(item_id)
    else:
        dlq[modality].append((item_id, reason, payload))

print("passed:", ", ".join(passed))
for modality, rows in dlq.items():
    for item_id, reason, _ in rows:
        print(f"DLQ[{modality}] {item_id}: {reason}")

# Reprocessing: порог уверенности снижен с 0.60 до 0.50, пробуем DLQ аудио ещё раз
min_conf = 0.50
for item_id, reason, payload in dlq["audio"]:
    new_reason = check_audio(payload)
    print(f"retry {item_id}:", "OK" if new_reason is None else new_reason)
