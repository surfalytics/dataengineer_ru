from collections import deque

# 1. FIFO: очередь отдаёт элементы в порядке прихода
queue = deque()
for name in ["Аня", "Борис", "Вера"]:
    queue.append(name)
print("FIFO:", queue.popleft(), "выходит первой")

# 2. Словарь Python хранит пары «ключ — значение»
phone_book = {"Аня": "+7-900-111", "Борис": "+7-900-222"}
print("Словарь:", phone_book["Борис"])


# 3. Связный список: вставка в начало занимает O(1) шагов
class Node:
    def __init__(self, value, next_node):
        self.value = value
        self.next = next_node


head = None
for value in [3, 2, 1]:
    head = Node(value, head)  # два действия, сколько бы узлов ни было

values = []
node = head
while node is not None:
    values.append(node.value)
    node = node.next
print("Список после трёх вставок в начало:", values)


# 4. Сортировка пузырьком меняет местами соседей
def bubble_sort(items):
    items = list(items)
    swaps = 0
    for end in range(len(items) - 1, 0, -1):
        for i in range(end):
            if items[i] > items[i + 1]:
                items[i], items[i + 1] = items[i + 1], items[i]
                swaps += 1
    return items, swaps


print("Пузырёк:", *bubble_sort([5, 2, 4, 1]))
