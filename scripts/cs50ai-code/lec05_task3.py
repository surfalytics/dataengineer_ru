# Задача 3: ядро горизонтальных границ и max-pooling.
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

image = np.zeros((6, 6), int)
image[:3, :] = 10
image[3:, :] = 50
kernel = np.array([[-1, -1, -1], [0, 0, 0], [1, 1, 1]])

fmap = (sliding_window_view(image, (3, 3)) * kernel).sum(axis=(2, 3))
print("карта признаков 4x4:")
print(fmap)
pooled = fmap.reshape(2, 2, 2, 2).max(axis=(1, 3))
print("после max-pooling 2x2:")
print(pooled)
