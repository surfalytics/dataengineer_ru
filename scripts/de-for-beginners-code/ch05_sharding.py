"""Глава 5: sharding. Выбор shard по user_id: правило из книги и вариант с хешем."""
from collections import Counter
from zlib import crc32


def get_shard(user_id: int) -> str:
    """Правило из книги: чётные id идут в shard1, нечётные в shard2."""
    return "shard1" if user_id % 2 == 0 else "shard2"


def get_shard_hash(user_id: int, shards: int = 4) -> str:
    """Хеш от ключа, номер shard = остаток от деления. crc32 стабилен между запусками."""
    return f"shard{crc32(str(user_id).encode()) % shards + 1}"


user_id = 12345
print(f"user_id={user_id} -> {get_shard(user_id)}")
print("SELECT * FROM", f"{get_shard(user_id)}.users WHERE user_id = {user_id}")

ids = range(1, 10_001)
print("по чётности:", dict(sorted(Counter(get_shard(i) for i in ids).items())))
print("по хешу:    ", dict(sorted(Counter(get_shard_hash(i) for i in ids).items())))
