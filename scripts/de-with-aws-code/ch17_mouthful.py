"""Глава 17: две очереди SQS у Netflix. Модель: сколько сообщений «в полёте» при одной и двух очередях.
Цифры придуманы для примера, это не данные Netflix."""
import random

LIMIT = 120_000        # квота SQS по умолчанию: сообщений в полёте
FILES_PER_MIN = 20_000 # новых файлов в минуту
MINUTES = 30
SPARK_MIN = 8          # сколько минут Spark job держит сообщения в полёте
BATCH_MB = 1_000       # целевой размер «горсти» файлов

random.seed(17)
# размер каждого файла в МБ, по минутам
sizes = [[random.randint(5, 15) for _ in range(FILES_PER_MIN)] for _ in range(MINUTES)]


def make_batches(files):
    """Группируем файлы в горсти по размеру. Читаем только метаданные, не сами файлы."""
    batches, cur = [], 0
    for s in files:
        cur += s
        if cur >= BATCH_MB:
            batches.append(cur)
            cur = 0
    return batches + ([cur] if cur else [])


def peak(per_minute, hold):
    """Максимум сообщений в полёте, если каждое живёт hold минут."""
    return max(sum(per_minute[max(0, t - hold + 1):t + 1]) for t in range(len(per_minute)))


one_queue = [len(m) for m in sizes]                       # одно сообщение на файл
mouthfuls = [len(make_batches(m)) for m in sizes]         # одно сообщение на горсть

p1 = peak(one_queue, SPARK_MIN)
p2a = peak(one_queue, 1)        # первая очередь: job читает только метаданные, до минуты
p2b = peak(mouthfuls, SPARK_MIN)  # вторая очередь: сообщения держит Spark

print(f"Одна очередь: пик в полёте {p1:,} (лимит {LIMIT:,}) -> {'ПРЕВЫШЕН' if p1 > LIMIT else 'ок'}")
print(f"Две очереди: очередь 1 пик {p2a:,}, очередь 2 пик {p2b:,}")
print(f"Файлов в горсти в среднем: {FILES_PER_MIN / mouthfuls[0]:.0f}")
print(f"Сообщений во второй очереди меньше на {100 - 100 * mouthfuls[0] / FILES_PER_MIN:.1f}%")
