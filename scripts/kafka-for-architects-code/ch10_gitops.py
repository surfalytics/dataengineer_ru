"""Глава 10: GitOps для Kafka. Желаемое состояние лежит в коде (как YAML в Git),
скрипт сравнивает его с кластером, строит план и применяет только разницу.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch10_gitops.py"""
import re
import time

from confluent_kafka.admin import (AdminClient, AlterConfigOpType, ConfigEntry,
                                   ConfigResource, NewPartitions, NewTopic)

BOOT = "localhost:9192"
PREFIX = "ch10-"
admin = AdminClient({"bootstrap.servers": BOOT})

# Желаемое состояние: так выглядел бы файл topics.yaml в Git.
DESIRED = {
    "ch10-profiles": {"partitions": 3, "replication": 1,
                      "config": {"cleanup.policy": "compact", "retention.ms": "604800000"}},
    "ch10-transactions": {"partitions": 3, "replication": 1,
                          "config": {"cleanup.policy": "delete", "retention.ms": "259200000"}},
}


def validate(desired):
    """Шаг 1 пайплайна: проверка правил (имена, партиции, retention)."""
    errors = []
    for name, spec in desired.items():
        if not re.fullmatch(r"ch10-[a-z0-9-]+", name):
            errors.append(f"{name}: имя не по правилам")
        if spec["partitions"] < 3:
            errors.append(f"{name}: меньше 3 партиций")
        if "retention.ms" not in spec["config"]:
            errors.append(f"{name}: не задан retention.ms")
    return errors


def read_cluster():
    """Текущее состояние кластера: партиции и значения нужных настроек."""
    meta = admin.list_topics(timeout=10).topics
    state = {}
    for name, t in meta.items():
        if not name.startswith(PREFIX):
            continue
        res = ConfigResource(ConfigResource.Type.TOPIC, name)
        cfg = admin.describe_configs([res])[res].result()
        state[name] = {"partitions": len(t.partitions),
                       "config": {k: v.value for k, v in cfg.items()}}
    return state


def plan(desired, actual):
    """Шаг 2: что нужно изменить. Ничего не применяет."""
    actions = []
    for name in sorted(desired):
        spec = desired[name]
        if name not in actual:
            actions.append(("create", name, spec))
            continue
        if spec["partitions"] > actual[name]["partitions"]:
            actions.append(("partitions", name, spec["partitions"]))
        for key, want in sorted(spec["config"].items()):
            have = actual[name]["config"].get(key)
            if have != want:
                actions.append(("config", name, (key, have, want)))
    for name in sorted(actual):
        if name not in desired:
            actions.append(("unmanaged", name, None))  # дрейф: только предупреждаем
    return actions


def show(actions):
    if not actions:
        print("  план пуст: кластер совпадает с Git")
    for kind, name, arg in actions:
        if kind == "create":
            print(f"  + создать {name} ({arg['partitions']} партиции)")
        elif kind == "partitions":
            print(f"  ~ {name}: партиций станет {arg}")
        elif kind == "config":
            print(f"  ~ {name}: {arg[0]} {arg[1]} -> {arg[2]}")
        else:
            print(f"  ! {name} есть в кластере, но нет в Git")


def apply(actions, desired):
    """Шаг 3: применяем только разницу. Дрейф (unmanaged) не трогаем."""
    for kind, name, arg in actions:
        if kind == "create":
            nt = NewTopic(name, num_partitions=arg["partitions"], replication_factor=arg["replication"],
                          config=arg["config"])
            admin.create_topics([nt])[name].result()
        elif kind == "partitions":
            admin.create_partitions([NewPartitions(name, arg)])[name].result()
        elif kind == "config":
            key, _, want = arg
            res = ConfigResource(ConfigResource.Type.TOPIC, name, incremental_configs=[
                ConfigEntry(key, want, incremental_operation=AlterConfigOpType.SET)])
            admin.incremental_alter_configs([res])[res].result()


def reset():
    """Чистим свои topic, чтобы вывод был одинаковым при каждом запуске."""
    names = [t for t in admin.list_topics(timeout=10).topics if t.startswith(PREFIX)]
    if names:
        for f in admin.delete_topics(names).values():
            f.result()
        for _ in range(30):
            if not [t for t in admin.list_topics(timeout=10).topics if t.startswith(PREFIX)]:
                break
            time.sleep(1)


def run(title):
    print(title)
    actions = plan(DESIRED, read_cluster())
    show(actions)
    apply(actions, DESIRED)
    time.sleep(1)


reset()
print("валидация:", validate(DESIRED) or "ok")
run("1. Первый запуск пайплайна")
run("2. Повторный запуск без изменений")

# Кто-то вручную правит кластер в обход Git.
res = ConfigResource(ConfigResource.Type.TOPIC, "ch10-profiles", incremental_configs=[
    ConfigEntry("retention.ms", "3600000", incremental_operation=AlterConfigOpType.SET)])
admin.incremental_alter_configs([res])[res].result()
admin.create_topics([NewTopic("ch10-hack", num_partitions=1, replication_factor=1)])["ch10-hack"].result()
time.sleep(1)
run("3. Периодическая проверка дрейфа после ручных правок")

# Изменение через pull request: партиций у profiles станет 6.
DESIRED["ch10-profiles"]["partitions"] = 6
run("4. После merge pull request (партиций 3 -> 6)")
run("5. Ещё один запуск")
