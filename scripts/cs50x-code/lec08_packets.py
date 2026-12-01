# Как TCP собирает данные из пакетов: каждый «конверт» несёт номер «k из n».
def split_into_packets(src, dst, port, data, size):
    chunks = [data[i:i + size] for i in range(0, len(data), size)]
    return [
        {"src": src, "dst": f"{dst}:{port}", "n": i + 1, "of": len(chunks), "payload": chunk}
        for i, chunk in enumerate(chunks)
    ]


def receive(packets):
    """Возвращает (данные, список недостающих номеров)."""
    got = {p["n"]: p["payload"] for p in packets}
    total = packets[0]["of"]
    missing = [n for n in range(1, total + 1) if n not in got]
    if missing:
        return None, missing
    return "".join(got[n] for n in sorted(got)), []


message = "HAPPY CAT PICTURE!"
packets = split_into_packets("5.6.7.8", "1.2.3.4", 80, message, size=5)
for p in packets:
    print(f"{p['src']} -> {p['dst']}  {p['n']} из {p['of']}  {p['payload']!r}")

# Пакеты идут разными путями и приходят в другом порядке.
arrived = [packets[2], packets[0], packets[3], packets[1]]
print("порядок прибытия:", [p["n"] for p in arrived])
print("собрано:", receive(arrived)[0])

# Один пакет потерялся: получатель видит дыру по номерам.
lost = [p for p in arrived if p["n"] != 3]
data, missing = receive(lost)
print("не хватает пакетов:", missing)

# Получатель просит повторить пакет 3, и данные собираются.
data, missing = receive(lost + [packets[2]])
print("после повтора:", data)
