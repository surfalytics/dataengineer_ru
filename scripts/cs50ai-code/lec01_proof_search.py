"""Лекция 1: доказательство как задача поиска. Состояние - вся база знаний."""
from collections import deque

def next_steps(kb):
    """Действия: правила вывода Modus Ponens и And Elimination. Порядок фиксирован."""
    for s in sorted(kb, key=repr):
        if isinstance(s, tuple) and s[0] == "imp" and s[1] in kb and s[2] not in kb:
            yield f"Modus Ponens: {s[1]} и ({s[1]} -> {s[2]})", s[2]
        if isinstance(s, tuple) and s[0] == "and":
            for part in s[1:]:
                if part not in kb:
                    yield f"And Elimination: из ({' and '.join(s[1:])})", part

def prove(start, goal):
    """Поиск в ширину: самое короткое доказательство, если оно есть."""
    frontier = deque([(frozenset(start), [])])
    explored = {frozenset(start)}
    while frontier:
        kb, path = frontier.popleft()
        if goal in kb:                                    # проверка цели
            return path, len(explored)
        for text, new in next_steps(kb):
            nxt = kb | {new}                              # модель переходов
            if nxt not in explored:
                explored.add(nxt)
                frontier.append((nxt, path + [f"{text} => {new}"]))
    return None, len(explored)

start = ["rain", ("imp", "rain", "inside"), ("imp", "inside", "window_closed"),
         ("and", "ron_here", "hermione_here")]
for goal in ["window_closed", "hermione_here", "sunny"]:
    path, seen = prove(start, goal)
    print(f"цель {goal}: состояний просмотрено {seen}")
    if path is None:
        print("  доказательства нет")
    for i, step in enumerate(path or [], 1):
        print(f"  шаг {i}. {step}")
