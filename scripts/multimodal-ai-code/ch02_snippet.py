import numpy as np

rng = np.random.default_rng(1)
img = rng.normal(size=512)
txt = rng.normal(size=384)
img, txt = img / np.linalg.norm(img), txt / np.linalg.norm(txt)
print(round(float(np.linalg.norm(img)), 3), img.shape, txt.shape, img.shape == txt.shape)

v = np.random.default_rng(0).normal(size=1024).astype("float32")
small = v[:128]            # Matryoshka: берём первые 128 измерений
bits = np.packbits(v > 0)  # binary quantization: 1 бит на число
print(v.nbytes, small.nbytes, bits.nbytes)
