# Объединяем обновления Jetson: вес = записи / (1 + отставание), у кого нет почвы, тот по ней не голосует
updates = [  # (записей, отставание в раундах, вес признака "изображение", вес признака "почва" или None)
    (400, 0, 2.00, -1.01),
    (200, 2, 2.00, -1.00),
    (300, 0, 1.98, None),
]
for j, name in enumerate(["изображение", "почва"]):
    pairs = [(n / (1 + stale), w[j]) for n, stale, *w in updates if w[j] is not None]
    avg = sum(a * b for a, b in pairs) / sum(a for a, _ in pairs)
    print(f"вес признака «{name}»: {avg:.2f} (голосов: {len(pairs)})")
