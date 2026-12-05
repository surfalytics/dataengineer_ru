import hashlib
import json


def h(obj):
    """Короткий хеш любого JSON-объекта."""
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()[:8]


def experiment(dataset, code_commit, config):
    data, code, cfg = h(dataset), h(code_commit), h(config)
    return {"data": data, "code": code, "config": cfg, "id": h([data, code, cfg])}


# Версии modality и логика alignment входят в версию датасета
dataset = {
    "modalities": {"video": "v2.3", "audio": "v1.8", "imu": "v3.1", "text": "v1.0"},
    "alignment": {"window_ms": 250, "imu_interp": "linear"},
}
config = {"lr": 0.001, "audio_encoder": "mfcc", "fusion": "concat"}
base = experiment(dataset, "commit-7f3a", config)

variants = {
    "те же входы": experiment(dataset, "commit-7f3a", config),
    "audio v1.9": experiment(
        {**dataset, "modalities": {**dataset["modalities"], "audio": "v1.9"}},
        "commit-7f3a", config),
    "окно 200 мс": experiment(
        {**dataset, "alignment": {**dataset["alignment"], "window_ms": 200}},
        "commit-7f3a", config),
    "wav2vec вместо mfcc": experiment(
        dataset, "commit-7f3a", {**config, "audio_encoder": "wav2vec"}),
}
print("base                ", base["id"], base["data"], base["code"], base["config"])
for name, e in variants.items():
    changed = [k for k in ("data", "code", "config") if e[k] != base[k]]
    print(f"{name:20}", e["id"], "изменилось:", changed or "ничего")
