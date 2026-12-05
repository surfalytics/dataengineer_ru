"""Глава 5: выравнивание по времени, early fusion, веса по качеству сигнала, пропавшая modality."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)

# 1. Две секунды: камера 30 FPS, lidar 10 Гц с небольшим джиттером времени (миллисекунды).
cam = pd.DataFrame({"ts": np.arange(0, 2000, 1000 / 30).round().astype(int)})
lidar = pd.DataFrame({"ts": np.arange(0, 2000, 100) + rng.integers(-8, 9, 20), "scan": range(20)}).sort_values("ts")
joined = pd.merge_asof(cam, lidar, on="ts", direction="nearest", tolerance=40)
print("кадров камеры:", len(cam), "| кадров со сканом lidar в пределах 40 мс:", int(joined.scan.notna().sum()))

# 2. Early fusion: склеиваем embeddings одного момента в один вектор.
cam_e, lid_e, aud_e = rng.normal(size=(3, 4))
print("early fusion:", np.concatenate([cam_e, lid_e, aud_e]).shape)


# 3. Веса по качеству сигнала (SNR): как attention, только правила пишем сами.
def weights(snr, temp=5.0):
    e = np.exp(np.array(list(snr.values())) / temp)
    return {k: round(float(v), 2) for k, v in zip(snr, e / e.sum())}


print("день :", weights({"camera": 20, "lidar": 18, "audio": 10}))
print("дождь:", weights({"camera": 4, "lidar": 18, "audio": 10}))

# 4. Пропавший radar: модель по камере и GPS (impute) против нулевого вектора.
X = rng.normal(size=(300, 8))                              # embeddings камеры (4) и GPS (4)
M = rng.normal(size=(8, 4))
radar = X @ M + 0.5 * rng.normal(size=(300, 4))            # radar связан с камерой и GPS
coef = np.linalg.lstsq(X[:250], radar[:250], rcond=None)[0]  # учимся на первых 250 моментах


def cos(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))


true = radar[250:]
imputed = X[250:] @ coef
print("сходство с настоящим radar, импутация:", round(np.mean([cos(a, b) for a, b in zip(imputed, true)]), 2))
print("сходство с настоящим radar, нулевой вектор:", round(np.mean([cos(np.zeros(4), b) for b in true]), 2))
