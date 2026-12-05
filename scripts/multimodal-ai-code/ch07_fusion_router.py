"""Глава 7: fusion по event time и inference router (без облака, без GPU).
Данные генерируются с фиксированным seed. Запуск: python3 -I ch07_fusion_router.py"""
from collections import Counter
import numpy as np

rng = np.random.default_rng(7)
MAX_GAP_MS = 500       # окно fusion: +-500 мс
LATENESS_MS = 800      # дольше этого запись считается опоздавшей
ENTROPY_LIMIT = 0.45   # выше: пересчитать в облаке
QUEUE_LIMIT = 8        # глубина очереди, после которой включаем batching


def normalize_soil(vwc_mv, ph_mv):
    """Вольты в понятные единицы: VWC в [0, 1], pH в [5.5, 7.5]."""
    vwc = (vwc_mv - 300) / 400
    ph = 5.5 + (ph_mv - 1500) / 300 * 2.0
    return round(float(np.clip(vwc, 0, 1)), 2), round(float(np.clip(ph, 5.5, 7.5)), 2)


def delay(n):  # обычно 50-300 мс, редко 1-2 секунды (повторы сотовой сети)
    d = rng.gamma(2.0, 70.0, n)
    spike = rng.random(n) < 0.05
    return np.where(spike, d + rng.uniform(900, 1500, n), d)


# Три участка. Датчик почвы есть только на двух.
frames, soil = [], []
for plot in ("Plot_001", "Plot_002", "Plot_003"):
    ev = np.arange(0, 60_000, 500) + rng.integers(0, 60, 120)
    for e, d in zip(ev, delay(len(ev))):
        frames.append(dict(plot=plot, event=int(e), arrival=int(e + d)))
    if plot != "Plot_003":
        ev = np.arange(0, 60_000, 1000) + rng.integers(0, 80, 60)
        for e, d in zip(ev, delay(len(ev))):
            v, p = normalize_soil(rng.integers(300, 700), rng.integers(1500, 1800))
            soil.append(dict(plot=plot, event=int(e), arrival=int(e + d), vwc=v, ph=p))

late_f = [f for f in frames if f["arrival"] - f["event"] > LATENESS_MS]
late_s = [s for s in soil if s["arrival"] - s["event"] > LATENESS_MS]
frames = [f for f in frames if f["arrival"] - f["event"] <= LATENESS_MS]
soil = [s for s in soil if s["arrival"] - s["event"] <= LATENESS_MS]
print(f"quarantine (опоздали больше {LATENESS_MS} мс): кадров {len(late_f)}, замеров почвы {len(late_s)}")

# Fusion: ближайший по event time замер того же участка в пределах MAX_GAP_MS
fused, vision_only, gaps = [], [], []
for f in frames:
    best = min((s for s in soil if s["plot"] == f["plot"]),
               key=lambda s: abs(s["event"] - f["event"]), default=None)
    gap = abs(best["event"] - f["event"]) if best else None
    if best and gap <= MAX_GAP_MS:
        fused.append((f, best, gap)); gaps.append(gap)
    else:
        vision_only.append(f)
n = len(frames)
print(f"fused: {len(fused)} ({len(fused)/n:.1%}), vision-only: {len(vision_only)} ({len(vision_only)/n:.1%})")
gaps = np.array(gaps)
print(f"align_gap: медиана {np.median(gaps):.0f} мс, p95 {np.percentile(gaps, 95):.0f} мс")

# Router: очередь, полнота записи, затем проверка entropy
paths, latency = Counter(), []
LAT = {"per_event": 100, "batched": 50 + 150, "vision_only": 80}   # мс, мок
records = [(f, True) for f, _, _ in fused] + [(f, False) for f in vision_only]
records.sort(key=lambda r: r[0]["event"])
for i, (rec, has_soil) in enumerate(records):
    depth = int(rng.poisson(3)) + (8 if (i // 40) % 4 == 3 else 0)  # мок: иногда приходит всплеск
    path = "vision_only" if not has_soil else ("batched" if depth >= QUEUE_LIMIT else "per_event")
    ms = LAT[path] + rng.normal(0, 10)
    entropy = rng.beta(2, 6)                                       # мок: неуверенность модели
    if entropy > ENTROPY_LIMIT:
        paths["escalate_cloud"] += 1; ms += 200
    paths[path] += 1; latency.append(ms)
for k in ("per_event", "batched", "vision_only", "escalate_cloud"):
    print(f"  {k:15s} {paths[k]}")
print(f"latency p50 {np.percentile(latency, 50):.0f} мс, p95 {np.percentile(latency, 95):.0f} мс")
