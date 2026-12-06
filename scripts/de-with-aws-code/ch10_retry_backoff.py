"""Глава 10: retry с exponential backoff. Мягкий сбой повторяем, жёсткий нет."""


class SoftError(Exception):
    """Временный сбой, например сеть."""


class HardError(Exception):
    """Сбой, который сам не пройдёт, например нет прав."""


def run_with_retry(step, interval=10, backoff_rate=1.5, max_retries=3):
    wait = interval
    for attempt in range(max_retries + 1):
        try:
            return step(attempt)
        except SoftError:
            if attempt == max_retries:
                raise
            print(f"  попытка {attempt + 1} не удалась, ждём {wait:g} с")
            wait *= backoff_rate


def flaky_network(attempt):  # первые две попытки падают
    if attempt < 2:
        raise SoftError("timeout")
    return "данные записаны"


def no_permission(attempt):
    raise HardError("AccessDenied")


print("мягкий сбой:")
print(" ", run_with_retry(flaky_network))
print("жёсткий сбой:")
try:
    run_with_retry(no_permission)
except HardError as err:
    print(f"  повторов нет, нужен человек: {err}")
