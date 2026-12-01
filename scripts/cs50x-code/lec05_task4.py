# Связный список на Python: узел, вставка в начало, обход и поиск
class Node:
    def __init__(self, value):
        self.value = value
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None  # пустой список: head указывает в никуда

    def prepend(self, value):
        # Новый узел сначала смотрит на старое начало, потом сам становится началом
        node = Node(value)
        node.next = self.head
        self.head = node

    def to_list(self):
        # Идём от head по ссылкам next, пока не дойдём до None
        result = []
        node = self.head
        while node is not None:
            result.append(node.value)
            node = node.next
        return result

    def search(self, value):
        node = self.head
        while node is not None:
            if node.value == value:
                return True
            node = node.next
        return False


numbers = LinkedList()
for value in [5, 3, 8, 1]:
    numbers.prepend(value)

print(" -> ".join(str(v) for v in numbers.to_list()))
print("есть 3:", numbers.search(3))
print("есть 7:", numbers.search(7))
