import hashlib


def checksum(data: bytes) -> str:
    """SHA-256: «цифровой отпечаток» данных."""
    return hashlib.sha256(data).hexdigest()


# 1. Одна буква меняет отпечаток целиком (пример из книги)
original = "The red fox jumps over the blue dog"
typo = "The red fox jumps ouer the blue dog"
print("оригинал:", checksum(original.encode())[:16])
print("опечатка:", checksum(typo.encode())[:16])

# 2. Проверка файла после передачи: сумму считаем до отправки и после получения
sent = b"order_id,amount\n1,100\n2,250\n"
sum_before = checksum(sent)
received_ok = sent
received_bad = sent.replace(b"250", b"950")
print("файл не менялся:", checksum(received_ok) == sum_before)
print("файл изменён в пути:", checksum(received_bad) == sum_before)


# 3. Секрет нельзя печатать в логи целиком: показываем только конец
def mask_secret(secret: str, visible: int = 4) -> str:
    return "*" * (len(secret) - visible) + secret[-visible:]


print("ключ в логе:", mask_secret("sk-live-1234567890abcd"))
