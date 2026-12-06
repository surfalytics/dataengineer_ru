"""Глава 16: как CloudFormation подставляет параметры в шаблон Glue job.

Шаблон книги записан как словарь (CloudFormation принимает и JSON).
Функция resolve заменяет {"Ref": ...} значениями параметров.
Это учебная модель, а не настоящий CloudFormation.
"""
import json

TEMPLATE = {
    "Parameters": {
        "JobName": {"Default": "streaming_views_by_category"},
        "IAMRoleName": {"Default": "DataEngGlueCWS3CuratedZoneRole"},
        "ScriptLocation": {"Default": "s3://data-product-film-demo/glueETL_code/job.py"},
        "NumberOfWorkers": {"Default": 2},
    },
    "Resources": {
        "GlueJob": {
            "Type": "AWS::Glue::Job",
            "Properties": {
                "Name": {"Ref": "JobName"},
                "Role": {"Ref": "IAMRoleName"},
                "Command": {"Name": "glueetl", "ScriptLocation": {"Ref": "ScriptLocation"}},
                "WorkerType": "G.1X",
                "NumberOfWorkers": {"Ref": "NumberOfWorkers"},
                "GlueVersion": "3.0",
            },
        }
    },
}


def resolve(node, params):
    if isinstance(node, dict):
        if set(node) == {"Ref"}:
            return params[node["Ref"]]
        return {k: resolve(v, params) for k, v in node.items()}
    return node


def deploy(template, overrides=None):
    params = {name: spec["Default"] for name, spec in template["Parameters"].items()}
    params.update(overrides or {})
    return resolve(template["Resources"], params)["GlueJob"]["Properties"]


def diff(old, new, path=""):
    for key in old:
        if isinstance(old[key], dict):
            diff(old[key], new[key], f"{path}{key}.")
        elif old[key] != new[key]:
            print(f"изменилось {path}{key}: {old[key]} -> {new[key]}")


if __name__ == "__main__":
    dev = deploy(TEMPLATE)
    prod = deploy(TEMPLATE, {"NumberOfWorkers": 10, "ScriptLocation": "s3://data-product-film-prod/glueETL_code/job.py"})
    print("dev: ", json.dumps(dev["Command"]), "workers =", dev["NumberOfWorkers"])
    print("prod:", json.dumps(prod["Command"]), "workers =", prod["NumberOfWorkers"])
    print("--- коммит: NumberOfWorkers 2 -> 3, pipeline обновляет stack ---")
    diff(dev, deploy(TEMPLATE, {"NumberOfWorkers": 3}))
