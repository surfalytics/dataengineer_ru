# Router: три вопроса из книги по порядку
QUEUE_LIMIT, ENTROPY_LIMIT = 8, 0.45

def route(has_soil, queue_depth, entropy):
    path = "vision-only" if not has_soil else ("batched" if queue_depth >= QUEUE_LIMIT else "per-event")
    return path + (" -> cloud" if entropy > ENTROPY_LIMIT else "")

for case in [(True, 2, 0.20), (True, 12, 0.30), (False, 2, 0.20), (True, 3, 0.60)]:
    print(case, "=>", route(*case))
