"""Редактирование PHI и RBAC: псевдоним, диапазон возраста, обобщённый диагноз, журнал доступа."""
import hashlib
import hmac

KEY = b"demo-key"  # в проде ключ секретный и лежит в KMS
CONDITION = {"cancer": "ONCOLOGICAL_CONDITION", "asthma": "RESPIRATORY_CONDITION"}
ROLES = {"admin": {"healthcare", "telemetry", "audit"}, "medical_staff": {"healthcare", "audit"},
         "cart_operator": {"telemetry"}, "auditor": {"audit"}}
access_log = []


def pseudonym(name):
    return "PATIENT_" + hmac.new(KEY, name.encode(), hashlib.sha256).hexdigest()[:8].upper()


def age_range(age):
    low = (age - 10) // 20 * 20 + 10
    return f"{low}-{low + 20}"


def redact(rec):
    return {"name": pseudonym(rec["name"]), "age": age_range(rec["age"]), "condition": CONDITION[rec["condition"]]}


def read(role, resource):
    allowed = resource in ROLES[role]
    access_log.append((role, resource, "allow" if allowed else "deny"))
    return allowed


patients = [{"name": "Anna Petrova", "age": 45, "condition": "cancer"},
            {"name": "Ivan Sidorov", "age": 62, "condition": "asthma"},
            {"name": "Anna Petrova", "age": 45, "condition": "cancer"}]  # тот же человек
for p in patients:
    print(p, "->", redact(p))
for role, resource in [("medical_staff", "healthcare"), ("cart_operator", "healthcare"), ("auditor", "audit")]:
    read(role, resource)
print(access_log)
