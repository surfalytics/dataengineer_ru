# Линейная аппроксимация ценности с разными базисами (глава 9)
import numpy as np

x = np.linspace(0, 1, 200)
smooth = x**2                          # гладкая ценность
cliff = np.where(x < 0.7, x, -1.0)     # обрыв: ценность резко падает

def poly(x, order=5):
    return np.stack([x**k for k in range(order + 1)], axis=1)

def fourier(x, order=5):
    return np.stack([np.cos(np.pi * k * x) for k in range(order + 1)], axis=1)

def rbf(x, n=6, width=0.12):
    centers = np.linspace(0, 1, n)
    return np.exp(-((x[:, None] - centers[None, :]) ** 2) / (2 * width**2))

bases = {
    "линейный": np.stack([np.ones_like(x), x], axis=1),
    "полиномиальный": poly(x),
    "Fourier": fourier(x),
    "radial": rbf(x),
}
print(f"{'базис':<16}{'гладкая':>10}{'обрыв':>10}")
for name, phi in bases.items():
    errs = []
    for target in (smooth, cliff):
        w, *_ = np.linalg.lstsq(phi, target, rcond=None)
        errs.append(np.sqrt(np.mean((phi @ w - target) ** 2)))
    print(f"{name:<16}{errs[0]:>10.4f}{errs[1]:>10.4f}")
