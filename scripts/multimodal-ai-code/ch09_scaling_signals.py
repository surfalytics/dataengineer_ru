"""Глава 9: у каждой modality свой сигнал автомасштабирования.
Сравниваем одно общее правило «CPU > 70%» с правилами по профилям modality.
Данные заданы вручную, случайности нет."""
import math
import pandas as pd

# Снимок нагрузки на четыре контура: что видит автоскейлер в этот момент
snap = pd.DataFrame([
    dict(modality="radiology", cpu=35, studies_queued=12, gb_per_study=4.0, gpu_mem_gb=40,
         watermark_lag_s=0, notes_waiting=0, p95_ms=0, replicas=2),
    dict(modality="telemetry", cpu=30, studies_queued=0, gb_per_study=0.0, gpu_mem_gb=0,
         watermark_lag_s=45, notes_waiting=0, p95_ms=0, replicas=6),
    dict(modality="notes", cpu=40, studies_queued=0, gb_per_study=0.0, gpu_mem_gb=0,
         watermark_lag_s=0, notes_waiting=11, p95_ms=0, replicas=3),
    dict(modality="inference", cpu=55, studies_queued=0, gb_per_study=0.0, gpu_mem_gb=0,
         watermark_lag_s=0, notes_waiting=0, p95_ms=320, replicas=4),
])

def uniform_rule(row):
    """Общее правило: масштабируем, только если CPU выше 70%."""
    return row.replicas + 1 if row.cpu > 70 else row.replicas

def modality_rule(row):
    """Правило по профилю: свой сигнал для каждой modality."""
    if row.modality == "radiology":      # GPU memory и размер батча
        return max(row.replicas, math.ceil(row.studies_queued * row.gb_per_study / row.gpu_mem_gb) + 1)
    if row.modality == "telemetry":      # отставание watermark
        return row.replicas + 2 if row.watermark_lag_s > 30 else row.replicas
    if row.modality == "notes":          # concurrency: не больше 2 заметок на контейнер
        return max(row.replicas, math.ceil(row.notes_waiting / 2))
    if row.modality == "inference":      # хвост задержки p95 > 200 ms
        return row.replicas + 1 if row.p95_ms > 200 else row.replicas
    return row.replicas

snap["uniform"] = snap.apply(uniform_rule, axis=1)
snap["by_modality"] = snap.apply(modality_rule, axis=1)
snap["signal"] = ["GPU memory + batch", "watermark lag", "concurrency", "p95 latency"]
print(snap[["modality", "signal", "cpu", "replicas", "uniform", "by_modality"]].to_string(index=False))
