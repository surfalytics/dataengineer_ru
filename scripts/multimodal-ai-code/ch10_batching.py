"""Length-bucketed batching, synchronization barrier с timeout и quantization INT8."""
import numpy as np

rng = np.random.default_rng(10)
lengths = rng.integers(4, 64, 64)            # длины последовательностей разных запросов
BATCH = 8


def padded_share(order):
    padded = total = 0
    for i in range(0, len(order), BATCH):
        chunk = order[i:i + BATCH]
        padded += chunk.max() * len(chunk)    # все дополняются нулями до самой длинной
        total += chunk.sum()
    return 1 - total / padded


print(f"доля нулевого padding: в порядке прихода {padded_share(lengths):.0%}, по корзинам длины {padded_share(np.sort(lengths)):.0%}")


def fuse(arrivals, timeout_ms=200):
    """Fusion стартует, когда пришли все embeddings или вышел timeout."""
    ready = {m: t for m, t in arrivals.items() if t <= timeout_ms}
    start = max(ready.values()) if len(ready) == len(arrivals) else timeout_ms
    return start, sorted(set(arrivals) - set(ready))


for arr in ({"video": 80, "audio": 120, "text": 60}, {"video": 80, "audio": 900, "text": 60}):
    start, lost = fuse(arr)
    print(f"fusion стартует на {start} ms, без: {lost or 'ничего'}")

weights = rng.normal(0, 0.5, 100_000).astype("float32")
scale = np.abs(weights).max() / 127
q = np.round(weights / scale).astype("int8")
err = np.abs(q.astype("float32") * scale - weights).max()
print(f"память: {weights.nbytes // 1000} KB -> {q.nbytes // 1000} KB ({1 - q.nbytes / weights.nbytes:.0%} меньше), макс. ошибка веса {err:.4f}")
