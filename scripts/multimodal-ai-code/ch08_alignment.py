import numpy as np

rng = np.random.default_rng(8)
T = 10.0
# Потеря кадров: видео молчит с 3.0 до 4.6 с, аудио нет в окне 6.5 с
video_t = np.arange(0, T, 1 / 30)
video_t = video_t[~((video_t > 3.0) & (video_t < 4.6))]
audio_t = np.array([t for t in np.arange(0, T, 0.5) if abs(t - 6.5) > 1e-9])
imu_t = np.arange(0, T, 0.01) + rng.normal(0, 0.001, 1000)  # 100 Hz с джиттером
imu_yaw = np.sin(imu_t)


def nearest(ts, t, tol):
    """Ближайший отсчёт в допуске ±tol секунд или None."""
    i = int(np.abs(ts - t).argmin())
    return float(ts[i]) if abs(ts[i] - t) <= tol else None


examples, skipped = [], {}
for t in np.arange(0.5, 9.5, 0.5):
    frame = nearest(video_t, t, 0.25)
    chunk = nearest(audio_t, t, 0.25)
    if frame is None or chunk is None:
        why = "нет кадра" if frame is None else "нет аудио"
        skipped.setdefault(why, []).append(round(float(t), 1))
        continue  # частичный пример не создаём
    yaw = float(np.interp(t, imu_t, imu_yaw))  # IMU подгоняем к целевой метке
    examples.append((round(float(t), 1), round(frame, 3), chunk, round(yaw, 3)))

print("целевых меток:", 18, "| примеров:", len(examples))
print("пропущено:", skipped)
print("первый пример (t, кадр, аудио, yaw):", examples[0])
