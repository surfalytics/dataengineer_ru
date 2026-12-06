"""Zone Maps: сколько блоков читает запрос по диапазону дат, если данные не отсортированы и если отсортированы."""
import random

random.seed(9)
ROWS = 100_000
BLOCK = 1_000  # строк в блоке (в Redshift блок весит 1 МБ)

# День года для каждой строки: заказы пришли в случайном порядке
days = [random.randrange(365) for _ in range(ROWS)]


def zone_map(values):
    """Для каждого блока храним минимум и максимум, как Redshift на leader node."""
    return [(min(values[i:i + BLOCK]), max(values[i:i + BLOCK])) for i in range(0, len(values), BLOCK)]


def blocks_to_read(zmap, low, high):
    """Блок читаем, только если его диапазон пересекается с фильтром."""
    return sum(1 for mn, mx in zmap if mx >= low and mn <= high)


low, high = 100, 129  # фильтр: 30 дней
for name, values in [("без sort key", days), ("с sort key по дню", sorted(days))]:
    zmap = zone_map(values)
    read = blocks_to_read(zmap, low, high)
    print(f"{name:20} читаем {read:3} из {len(zmap)} блоков")
