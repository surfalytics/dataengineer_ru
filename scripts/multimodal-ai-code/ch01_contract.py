"""Data contract для трёх modalities: принять, отклонить или поместить в карантин."""
from datetime import datetime, timedelta

import numpy as np
from PIL import Image

REQUIRED = ["entity_id", "encounter_id", "modality", "timestamp", "provenance", "quality_score"]
KNOWN_PATIENTS = {"P001", "P002"}
INGEST_TIME = datetime(2025, 9, 22, 14, 30)
rng = np.random.default_rng(7)


def xray(flat):
    """Картинка 28x28 в градациях серого (как в ChestMNIST). flat=True: пустой чёрный кадр."""
    pixels = np.zeros((28, 28)) if flat else rng.normal(120, 40, (28, 28)).clip(0, 255)
    return Image.fromarray(pixels.astype("uint8"), "L")


def image_quality(img):
    return round(min(1.0, float(np.asarray(img).std()) / 40), 2)  # плоский кадр = плохое качество


def record(entity, modality, quality, hours=0, provenance="auto_ingest_v2.1"):
    return {"entity_id": entity, "encounter_id": "enc_001", "modality": modality,
            "timestamp": INGEST_TIME - timedelta(hours=hours), "provenance": provenance,
            "quality_score": quality}


def check(rec):
    missing = [f for f in REQUIRED if rec.get(f) in (None, "")]
    if missing:
        return "reject", "нет полей: " + ", ".join(missing)
    if rec["entity_id"] not in KNOWN_PATIENTS:
        return "reject", "неизвестный пациент"
    if abs(rec["timestamp"] - INGEST_TIME) > timedelta(hours=24):
        return "reject", "timestamp дальше 24 часов от приёма"
    if rec["quality_score"] < 0.3:
        return "quarantine", "quality_score ниже 0.3"
    return "accept", "ок"


records = [
    record("P001", "xray", image_quality(xray(flat=False))),
    record("P001", "note", 0.9),
    record("P001", "vitals", 1.0),
    record("P002", "xray", image_quality(xray(flat=True))),
    record("P999", "note", 0.8),
    record("P002", "vitals", 1.0, hours=72),
    record("P002", "note", 0.9, provenance=""),
]
for rec in records:
    verdict, reason = check(rec)
    print(f"{rec['entity_id']} {rec['modality']:<6} {verdict:<10} {reason}")
