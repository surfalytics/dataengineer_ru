"""Глава 4: ELT и эволюция схемы. Raw не меняется, при смене модели пересчитываем только embeddings."""
import hashlib

import numpy as np

RAW = {  # raw layer: что пришло, то и лежит
    "rev-1": "Cold ramen, terrible!",
    "rev-2": "Great salmon bowl",
    "rev-3": "Fries were soggy",
}
REGISTRY = {  # schema registry: контракт modality по версиям
    "v1": {"model": "emb-a", "dim": 8},
    "v2": {"model": "emb-b", "dim": 12},
}
feature_store = {}


def embed(text, model, dim):
    """Мок embedding: вектор из seed, который зависит от модели и текста."""
    seed = int.from_bytes(hashlib.sha256(f"{model}|{text}".encode()).digest()[:8], "big")
    v = np.random.default_rng(seed).normal(size=dim)
    return v / np.linalg.norm(v)


def fingerprint():
    return hashlib.sha256(repr(sorted(RAW.items())).encode()).hexdigest()[:12]


def transform(version, ids):
    spec = REGISTRY[version]
    for i in ids:
        feature_store[i] = {"vec": embed(RAW[i], spec["model"], spec["dim"]), "source_id": i,
                            "model": spec["model"], "schema_version": version,
                            "created": "2026-04-13T11:45:20"}


def versions():
    out = {}
    for r in feature_store.values():
        out[r["schema_version"]] = out.get(r["schema_version"], 0) + 1
    return out


before = fingerprint()
transform("v1", ["rev-1", "rev-2"])
print("feature store:", versions(), "dim:", len(feature_store["rev-1"]["vec"]))

# Новая модель: размерность 8 -> 12. Новые данные идут сразу в v2.
transform("v2", ["rev-3"])
try:
    feature_store["rev-1"]["vec"] @ feature_store["rev-3"]["vec"]
except ValueError as e:
    print("сравнить v1 и v2 нельзя:", str(e)[:60])

# Фоновая задача: пересчитать старые строки из raw, без повторного приёма
stale = [k for k, r in feature_store.items() if r["schema_version"] != "v2"]
transform("v2", stale)
print("re-embedding:", stale, "->", versions())
print("raw не изменился:", fingerprint() == before)


def trace(key):
    """Путь назад от embedding к исходному артефакту."""
    r = feature_store[key]
    return {"embedding": key, "model": r["model"], "schema": r["schema_version"],
            "created": r["created"], "raw_text": RAW[r["source_id"]]}


print(trace("rev-1"))
