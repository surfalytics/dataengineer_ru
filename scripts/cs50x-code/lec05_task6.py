# Стек на list проверяет скобки, очередь на deque обрабатывает задачи по порядку
from collections import deque

PAIRS = {")": "(", "]": "[", "}": "{"}


def is_balanced(text):
    stack = []
    for ch in text:
        if ch in "([{":
            stack.append(ch)  # push
        elif ch in PAIRS:
            # Закрывающая скобка должна совпасть с верхней открывающей
            if not stack or stack.pop() != PAIRS[ch]:  # pop
                return False
    return not stack  # в конце стек должен быть пуст


for text in ["(a[b]{c})", "(a[b)]", "((a)"]:
    print(text, "->", is_balanced(text))

queue = deque()
for job in ["load", "clean", "save"]:
    queue.append(job)  # enqueue
while queue:
    print("выполняем:", queue.popleft())  # dequeue
