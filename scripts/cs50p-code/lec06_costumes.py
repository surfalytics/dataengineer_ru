# не запускается: нужна библиотека Pillow
# Собираем анимированный GIF из картинок, имена которых даны в командной строке
import sys

from PIL import Image

images = []
for arg in sys.argv[1:]:
    images.append(Image.open(arg))

images[0].save(
    "costumes.gif", save_all=True, append_images=images[1:], duration=200, loop=0
)
