"""Глава 8: проверка спецификации контракта (шаг definition time в стиле Adevinta Spain)."""
import json

from jsonschema import Draft202012Validator

# Правила для самой спецификации контракта (мета-схема)
SPEC_SCHEMA = {
    "type": "object",
    "required": ["contract_name", "contract_version", "schema", "landing_source", "pii_fields", "slas"],
    "properties": {
        "contract_name": {"type": "string", "minLength": 1},
        "contract_version": {"type": "string", "pattern": "^[0-9]+$"},
        "schema": {
            "type": "object",
            "required": ["format", "location"],
            "properties": {"format": {"enum": ["jsonSchema"]}},
        },
        "landing_source": {"type": "object", "required": ["kafka_topic"]},
        "pii_fields": {"type": "array", "items": {"type": "string"}},
        "slas": {
            "type": "object",
            "required": ["owner", "contact_support", "data_periodicity", "time_to_recover", "retention"],
            "properties": {
                "owner": {"type": "string", "pattern": "^team-"},
                "data_periodicity": {"enum": ["daily", "hourly"]},
            },
        },
    },
}

# Черновик, который генерирует AI: часть полей осталась незаполненной
draft = json.loads("""
{
  "contract_name": "PublishAdEvent",
  "contract_version": "1",
  "schema": {"format": "jsonSchema", "location": {"url": "https://schemas.example.com/events/PublishAdEvent/1.json"}},
  "landing_source": {"kafka_topic": "pub.ads"},
  "pii_fields": ["email"],
  "slas": {"owner": "team-ads", "contact_support": "<FILL>", "data_periodicity": "<daily/hourly>",
           "time_to_recover": "<FILL>", "retention": "<FILL>"}
}
""")

# Тот же контракт после проверки producer и consumer
reviewed = json.loads(json.dumps(draft))
reviewed["slas"].update(contact_support="#team-ads-support", data_periodicity="hourly",
                        time_to_recover="4h", retention="365d")


def find_placeholders(obj, path=""):
    """Ищет значения вида <...>, которые никто не заполнил."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            yield from find_placeholders(value, f"{path}/{key}")
    elif isinstance(obj, str) and obj.startswith("<") and obj.endswith(">"):
        yield f"{path}: не заполнено ({obj})"


def validate_spec(spec):
    validator = Draft202012Validator(SPEC_SCHEMA)
    problems = [f"/{'/'.join(map(str, e.absolute_path))}: {e.message}" for e in validator.iter_errors(spec)]
    problems += list(find_placeholders(spec))
    return sorted(problems)


for name, spec in [("draft", draft), ("reviewed", reviewed)]:
    problems = validate_spec(spec)
    print(f"{name}: {'OK, можно создавать DAG' if not problems else 'отклонён'}")
    for p in problems:
        print("  -", p)
