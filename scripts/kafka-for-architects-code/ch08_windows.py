"""Глава 8: окна tumbling, hopping, session и grace period на списке меток времени.
Запуск: python3 -I scripts/kafka-for-architects-code/ch08_windows.py"""
ts = [1, 2, 4, 6, 9, 10, 13]  # метки времени событий одного ключа


def tumbling(events, size):
    out = {}
    for t in events:
        start = t - t % size
        out[(start, start + size)] = out.get((start, start + size), 0) + 1
    return dict(sorted(out.items()))


def hopping(events, size, advance):
    out = {}
    for t in events:
        start = (t // advance) * advance
        while start >= 0 and start > t - size:                  # окно [start, start+size) содержит t
            out[(start, start + size)] = out.get((start, start + size), 0) + 1
            start -= advance
    return dict(sorted(out.items()))


def session(events, gap):
    groups = [[events[0]]]
    for t in events[1:]:
        if t - groups[-1][-1] > gap:             # тишина дольше gap закрывает сессию
            groups.append([])
        groups[-1].append(t)
    return {(g[0], g[-1]): len(g) for g in groups}


print("tumbling, размер 5   ", tumbling(ts, 5))
print("hopping, размер 5, шаг 3", hopping(ts, 5, 3))
print("session, gap 2       ", session(ts, 2))


def window_count(arrivals, size, grace):
    """Считает события окна [0, size). Окно закрыто, когда время потока >= конец окна + grace."""
    stream_time, count, dropped = 0, 0, []
    for t in arrivals:
        stream_time = max(stream_time, t)        # время потока: самая большая метка, что уже видели
        if t >= size:
            continue                             # событие другого окна
        if stream_time >= size + grace:
            dropped.append(t)
        else:
            count += 1
    return count, dropped


late = [1, 4, 6, 3, 9, 2]                        # 3 и 2 пришли поздно
for grace in (1, 3):
    count, dropped = window_count(late, 5, grace)
    print(f"grace {grace}: в окно [0, 5) попало {count}, отброшено {dropped}")
