MAX_RETRIES = 3

for attempt in range(1, MAX_RETRIES + 1):
    print("попытка", attempt, "из", MAX_RETRIES)

# Python не запрещает менять «константу»: это только договорённость
MAX_RETRIES = 5
print("Теперь MAX_RETRIES =", MAX_RETRIES)


class Loader:
    BATCH_SIZE = 2  # константа класса

    def load(self, rows):
        for start in range(0, len(rows), Loader.BATCH_SIZE):
            print(rows[start:start + Loader.BATCH_SIZE])


Loader().load([1, 2, 3, 4, 5])
