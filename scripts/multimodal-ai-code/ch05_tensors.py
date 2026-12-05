"""Глава 5: любая modality становится tensor. Данные и encoders сделаны здесь, без скачивания."""
import hashlib

import numpy as np
from PIL import Image, ImageDraw


def project(x, dim):
    """Мок encoder: сжимаем вход до 64 чисел и умножаем на фиксированную матрицу."""
    x = x.reshape(-1).astype(np.float64)
    edges = np.linspace(0, len(x), 65, dtype=int)
    pooled = np.add.reduceat(x, edges[:-1]) / np.diff(edges)
    v = pooled @ (np.random.default_rng(dim).normal(size=(64, dim)) / 8)
    return v / np.linalg.norm(v)


def text_tensor(s):
    """Текст: каждое слово попадает в свой слот вектора через hash (md5, он не зависит от запуска)."""
    v = np.zeros(768)
    for tok in s.lower().split():
        v[int(hashlib.md5(tok.encode()).hexdigest(), 16) % 768] += 1
    return v / np.linalg.norm(v)


def frame(x_pos):
    """Кадр камеры 640x480: дорога и «пешеход» в точке x_pos. Preprocessing: resize 224, normalize, CHW."""
    img = Image.new("RGB", (640, 480), (90, 90, 100))
    ImageDraw.Draw(img).rectangle([x_pos, 200, x_pos + 40, 330], fill=(220, 60, 40))
    a = np.asarray(img.resize((224, 224)), dtype=np.float32) / 255.0
    a = (a - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    return a.transpose(2, 0, 1).astype(np.float32)


def mel_spectrogram(wave, sr=16000, n_fft=400, n_mels=128, frames=100):
    hop = (len(wave) - n_fft) // (frames - 1)
    idx = np.arange(n_fft)[None, :] + hop * np.arange(frames)[:, None]
    power = np.abs(np.fft.rfft(wave[idx] * np.hanning(n_fft), axis=1)) ** 2
    mel = lambda f: 2595 * np.log10(1 + f / 700)
    pts = 700 * (10 ** (np.linspace(0, mel(sr / 2), n_mels + 2) / 2595) - 1)
    bins = np.fft.rfftfreq(n_fft, 1 / sr)
    fb = np.zeros((n_mels, len(bins)))
    for i in range(n_mels):
        lo, c, hi = pts[i:i + 3]
        fb[i] = np.clip(np.minimum((bins - lo) / (c - lo), (hi - bins) / (hi - c)), 0, None)
    return np.log1p(fb @ power.T)


rng = np.random.default_rng(5)
t = np.arange(5 * 16000) / 16000
wave = np.sin(2 * np.pi * 800 * t) + 0.3 * rng.normal(size=len(t))  # «сирена» + шум
points = np.c_[rng.uniform(-30, 30, (20000, 2)), rng.uniform(0, 3, 20000), rng.uniform(0, 1, 20000)]
bev = np.histogram2d(points[:, 0], points[:, 1], bins=64, weights=points[:, 3])[0]

img = frame(100)
video = np.stack([frame(100 + 10 * i) for i in range(16)])[None]
spec = mel_spectrogram(wave)
rows = [
    ("text", "Approaching intersection", text_tensor("Approaching intersection"), 768),
    ("audio", "mel spectrogram", spec, 512),
    ("image", "кадр", img, 512),
    ("image", "батч кадров", img[None], 512),
    ("video", "клип 16 кадров", video, 1024),
    ("lidar", "облако точек N x 4", points, 512),
    ("lidar", "bird's-eye view", bev, 512),
]
print(f"{'modality':<10}{'вход':<26}{'shape':<22}{'rank'}  embedding")
for mod, what, x, dim in rows:
    emb = x if mod == "text" else project(x, dim)
    print(f"{mod:<10}{what:<26}{str(list(x.shape)):<22}{x.ndim}     {list(emb.shape)}, норма {np.linalg.norm(emb):.1f}")
