"""Глава 10: pipeline из упражнения книги, запущенный локально.
Два Lambda-обработчика из книги плюс мини-интерпретатор state machine
(Task, Choice, Pass, Succeed, Fail, Catch). Это упрощённая модель, не настоящий ASL."""
import os
import urllib.parse

# «Случайные» числа заданы заранее: так вывод всегда одинаковый.
# В книге здесь randint(0, 2).
RANDOM_VALUES = iter([1, 0, 2])


def check_file_ext(event):  # Lambda dataeng-check-file-ext
    bucket = event["detail"]["bucket"]["name"]
    key = urllib.parse.unquote_plus(event["detail"]["object"]["key"], encoding="utf-8")
    _, file_extension = os.path.splitext(key)
    return {"file_extension": file_extension, "bucket": bucket, "key": key}


def random_failure(event):  # Lambda dataeng-random-failure-generator
    value = next(RANDOM_VALUES)
    return 10 / value  # при value == 0 будет ZeroDivisionError


def sns_publish(data):  # SNS topic dataeng-failure-notification
    print("    письмо:", data["Payload"])
    return data


MACHINE = {
    "StartAt": "Check File Extension",
    "States": {
        "Check File Extension": {"Type": "Task", "Fn": check_file_ext, "Next": "Choice"},
        "Choice": {
            "Type": "Choice",
            "Rules": [{"Var": "file_extension", "Equals": ".csv", "Next": "Process CSV"}],
            "Default": "Pass - Invalid File Ext",
        },
        "Process CSV": {"Type": "Task", "Fn": random_failure, "Next": "Success",
                        "Catch": "SNS Publish"},
        "Pass - Invalid File Ext": {"Type": "Pass", "Result": {"Error": "InvalidFileFormat"},
                                    "Next": "SNS Publish"},
        "SNS Publish": {"Type": "Task", "Fn": sns_publish, "Next": "Fail"},
        "Success": {"Type": "Succeed"},
        "Fail": {"Type": "Fail"},
    },
}


def run(machine, data):
    name, path = machine["StartAt"], []
    while True:
        path.append(name)
        state = machine["States"][name]
        kind = state["Type"]
        if kind in ("Succeed", "Fail"):
            return kind, path
        if kind == "Task":
            try:
                result = state["Fn"](data)
                if isinstance(result, dict):  # число из Process CSV дальше не нужно
                    data = result
            except Exception as err:  # Catch: States.ALL
                data = {**data, "Payload": {"Error": type(err).__name__}}
                name = state["Catch"]
                continue
            name = state["Next"]
        elif kind == "Pass":
            data = {**data, "Payload": state["Result"]}
            name = state["Next"]
        elif kind == "Choice":
            name = state["Default"]
            for rule in state["Rules"]:
                if data[rule["Var"]] == rule["Equals"]:
                    name = rule["Next"]
                    break


for key in ["chapter10/", "chapter10/data.csv", "chapter10/data.csv",
            "chapter10/data.csv", "chapter10/report.pdf"]:
    event = {"detail": {"bucket": {"name": "dataeng-clean-zone"}, "object": {"key": key}}}
    status, path = run(MACHINE, event)
    print(f"{key} -> {status}")
    print("    путь:", " > ".join(path))
