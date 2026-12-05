"""Composite manifest, canary 90/10 и граф отката. Модели — mock: фиксированные матрицы."""
import hashlib, json, zlib
import numpy as np

REQUIRED = ["version", "status", "encoders", "fusion", "preprocessing", "ontology", "serving"]
manifest = {
    "version": "2.4", "status": "CANARY",
    "encoders": {"video": "resnet50_v3/FP16/edge-tpu", "audio": "whisper_v2.1/INT8/mid-gpu",
                 "text": "bert_ocr_v1.2/FP16/mid-gpu", "telemetry": "ffn_v1.0/FP32/cpu"},
    "fusion": "xattn_v2.4", "preprocessing": "pipeline_v3.1",
    "ontology": {"labels": "labels_v5", "tokenizer": "bpe_v2"},
    "serving": {"framework": "triton", "max_batch_size": 8, "timeout_ms": 2000, "fallback_policy": "drop_modality"},
}
missing = [f for f in REQUIRED if f not in manifest]
digest = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()
print("missing fields:", missing or "none", "| integrity:", "sha256:" + digest[:10] + "...")

# Mock-модель: fusion = одна матрица 4 modality x 8 признаков -> 7 команд. Кандидат = база + малый шум.
rng = np.random.default_rng(24)
W_stable = rng.normal(0, 0.3, (32, 7))
W_canary = W_stable + rng.normal(0, 0.02, (32, 7))
requests = rng.normal(0, 1, (500, 32))
lat_stable = rng.normal(142, 12, 500)
lat_canary = rng.normal(139, 12, 500)


def route(request_id):                      # детерминированное деление трафика 90/10
    return "canary" if zlib.crc32(str(request_id).encode()) % 100 < 10 else "stable"


routes = np.array([route(i) for i in range(500)])
is_c = routes == "canary"
divergence = np.linalg.norm(requests[is_c] @ W_canary - requests[is_c] @ W_stable, axis=1)
report = {
    "stable": dict(n=int((~is_c).sum()), p95=float(np.percentile(lat_stable[~is_c], 95))),
    "canary": dict(n=int(is_c.sum()), p95=float(np.percentile(lat_canary[is_c], 95)),
                   divergence=float(divergence.mean())),
}
checks = {"p95 не хуже базы +10%": report["canary"]["p95"] <= 1.10 * report["stable"]["p95"],
          "расхождение действий < 0.5": report["canary"]["divergence"] < 0.5}
for k, v in report.items():
    print(k, {a: round(b, 2) if isinstance(b, float) else b for a, b in v.items()})
print("canary:", "PROMOTE" if all(checks.values()) else "HOLD", checks)


def rollback(drifted):
    """Граф отката: одна modality — убрать её, несколько — вернуть последний хороший manifest."""
    if not drifted:
        return "serve: всё в норме"
    if len(drifted) == 1:
        return f"fallback: serve без {drifted[0]} (reduced-modality)"
    return "full rollback: manifest 2.3"


for d in ([], ["audio"], ["audio", "video"]):
    print(d, "->", rollback(d))
