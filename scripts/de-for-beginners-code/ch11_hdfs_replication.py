"""Глава 11: блоки HDFS и репликация. Что остаётся доступным, когда узлы падают."""
from itertools import combinations
from math import ceil

FILE_MB = 1024          # файл 1 ГБ
BLOCK_MB = 128          # размер блока
REPLICATION = 3         # replication factor по умолчанию
NODES = ["dn1", "dn2", "dn3", "dn4"]
RACKS = {"dn1": "rack1", "dn2": "rack1", "dn3": "rack2", "dn4": "rack2"}

n_blocks = ceil(FILE_MB / BLOCK_MB)
print(f"блоков: {n_blocks}, копий каждого: {REPLICATION}, всего копий: {n_blocks * REPLICATION}")

# Простое размещение: копии блока идут на три разных узла по кругу.
placement = {}
for b in range(n_blocks):
    placement[b] = [NODES[(b + k) % len(NODES)] for k in range(REPLICATION)]
for b, nodes in placement.items():
    racks = sorted({RACKS[n] for n in nodes})
    print(f"блок {b}: {nodes}, стойки: {racks}")


def lost_blocks(dead):
    """Блоки, у которых не осталось ни одной живой копии."""
    return [b for b, nodes in placement.items() if all(n in dead for n in nodes)]


for failed in (1, 2, 3):
    worst = max(len(lost_blocks(set(c))) for c in combinations(NODES, failed))
    print(f"упало узлов: {failed}, в худшем случае потеряно блоков: {worst}")
