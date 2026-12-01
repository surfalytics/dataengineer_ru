def read_rows(n):
    # имитация большого файла: строки появляются по одной
    for i in range(1, n + 1):
        yield {"id": i, "amount": i % 7}


def batches(rows, size):
    batch = []
    for row in rows:
        batch.append(row)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch


count = 0
total = 0
for batch in batches(read_rows(10_050), 1_000):
    count += 1
    total += sum(row["amount"] for row in batch)
print("пачек:", count, "сумма:", total)
