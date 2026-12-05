import numpy as np
from scipy.linalg import sqrtm

rng = np.random.default_rng(8)
BINS = np.linspace(-4, 8, 25)


def frechet(a, b):
    """Расстояние Фреше между двумя наборами embedding (для видео)."""
    c1, c2 = np.cov(a, rowvar=False), np.cov(b, rowvar=False)
    s = sqrtm(c1 @ c2).real
    return float(((a.mean(0) - b.mean(0)) ** 2).sum() + np.trace(c1 + c2 - 2 * s))


def hist(x):
    p, _ = np.histogram(x, bins=BINS)
    return (p + 1e-6) / (p + 1e-6).sum()


def kl(p, q):
    """KL-дивергенция гистограмм (для аудио)."""
    return float((p * np.log(p / q)).sum())


base = {"video": rng.normal(0, 1, (400, 4)), "audio": rng.normal(0, 1, 2000),
        "text": rng.normal(20, 2, 400), "imu": rng.normal(0, 1, 400)}
THR = {"video": 0.25, "audio": 0.10, "text": 1.0, "imu": 0.5}
N_SUSTAINED = 3
hist_flags = {m: [] for m in THR}
print("окно  video  audio   text    imu")
for w in range(8):
    audio_shift = 1.5 if w >= 4 else 0.0           # новый микрофон с окна 4
    video_shift = 1.0 if w == 2 else 0.0           # разовый выброс, не сдвиг
    cur = {"video": rng.normal(video_shift, 1, (400, 4)),
           "audio": rng.normal(audio_shift, 1, 2000),
           "text": rng.normal(20, 2, 400), "imu": rng.normal(0, 1, 400)}
    val = {"video": frechet(base["video"], cur["video"]),
           "audio": kl(hist(cur["audio"]), hist(base["audio"])),
           "text": abs(cur["text"].mean() - base["text"].mean()),   # сдвиг perplexity
           "imu": abs(cur["imu"].mean() - base["imu"].mean()) / base["imu"].std()}
    row = []
    for m in THR:
        over = val[m] > THR[m]
        hist_flags[m].append(over)
        row.append(f"{val[m]:6.2f}{'*' if over else ' '}")
    print(f"{w:4}  " + " ".join(row))

for m, flags in hist_flags.items():
    hit = next((w for w in range(N_SUSTAINED - 1, 8)
                if all(flags[w - N_SUSTAINED + 1: w + 1])), None)
    print(f"{m:6}", "retraining в окне %d" % hit if hit is not None else "без retraining")


def gate(prod, cand, drifted, margin=0.02, max_latency_ms=120):
    """Ворота promotion: лучше на дрейфующей modality, не хуже на остальных, в бюджете latency."""
    if cand["acc"][drifted] - prod["acc"][drifted] < margin:
        return False, f"{drifted}: прирост меньше {margin}"
    for m, a in prod["acc"].items():
        if cand["acc"][m] < a - 0.005:
            return False, f"{m}: качество упало"
    if cand["latency_ms"] > max_latency_ms:
        return False, f"latency {cand['latency_ms']} мс выше бюджета {max_latency_ms}"
    return True, "promotion"


prod = {"acc": {"video": 0.90, "audio": 0.71}, "latency_ms": 80}
audio_only = {"acc": {"video": 0.90, "audio": 0.84}, "latency_ms": 82}
slow_video = {"acc": {"video": 0.93, "audio": 0.71}, "latency_ms": 128}   # +60% latency
print("новый audio encoder:", gate(prod, audio_only, "audio"))
print("новый video-препроцессор:", gate(prod, slow_video, "video"))
