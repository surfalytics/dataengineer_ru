# Свёртка и max-pooling на маленьких сетках чисел.
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


def convolve(image, kernel):
    # окно скользит с шагом 1, без полей: размер результата меньше на (k - 1)
    windows = sliding_window_view(image, kernel.shape)
    return (windows * kernel).sum(axis=(2, 3))


def max_pool(image, size=2):
    h, w = image.shape
    return image.reshape(h // size, size, w // size, size).max(axis=(1, 3))


image = np.array([[10, 20, 30, 40],
                  [10, 20, 30, 40],
                  [20, 30, 40, 50],
                  [20, 30, 40, 50]])
sharpen = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
print("Картинка 4x4, ядро 3x3 -> карта признаков 2x2:")
print(convolve(image, sharpen))

edge = np.array([[-1, -1, -1], [-1, 8, -1], [-1, -1, -1]])
flat = np.full((3, 3), 20)
step = np.array([[20, 20, 20], [50, 50, 50], [50, 50, 50]])
print("Ядро границ, ровный участок:", convolve(flat, edge)[0, 0])
print("Ядро границ, участок с границей:", convolve(step, edge)[0, 0])

# Вертикальная граница: слева тёмное, справа светлое
picture = np.zeros((6, 6), int)
picture[:, 3:] = 9
print("Картинка 6x6 с вертикальной границей:")
print(picture)
print("Ответ ядра границ (4x4):")
print(convolve(picture, edge))

# max-pooling 2x2 и устойчивость к сдвигу на один пиксель
a = np.zeros((4, 4), int); a[0, 0] = 9
b = np.zeros((4, 4), int); b[1, 1] = 9
print("max-pooling, пятно в углу:\n", max_pool(a))
print("max-pooling, пятно сдвинуто на пиксель:\n", max_pool(b))
