"""Глава 3: слой представления. Сырые артефакты становятся типизированными объектами
с общим контрактом: тип, entity_id, поля, provenance, версия политики."""

CONTRACT_KEYS = {"object_type", "entity_id", "fields", "provenance", "policy_version"}
PROVENANCE_KEYS = {"extractor", "version", "extracted_at", "confidence"}


def make_object(object_type, entity_id, fields, extractor, version, confidence, policy="kyc-2025.3"):
    return {
        "object_type": object_type,
        "entity_id": entity_id,
        "fields": fields,
        "provenance": {
            "extractor": extractor,
            "version": version,
            "extracted_at": "2025-10-01T10:01:12Z",
            "confidence": confidence,
        },
        "policy_version": policy,
    }


def check_contract(obj):
    """Возвращает список нарушений контракта. Пустой список: объект годится."""
    problems = [f"нет поля {k}" for k in sorted(CONTRACT_KEYS - obj.keys())]
    prov = obj.get("provenance") or {}
    problems += [f"нет provenance.{k}" for k in sorted(PROVENANCE_KEYS - prov.keys())]
    conf = prov.get("confidence")
    if conf is not None and not 0 <= conf <= 1:
        problems.append("confidence вне диапазона 0..1")
    return problems


# Сырые артефакты, как их вернули бы парсеры. Здесь они заданы вручную.
raw_passport = {"name": "Laura Russo", "dob": "1990-04-12", "mrz_conf": 0.97}  # результат OCR
raw_voice = [("00:00", "my salary is four thousand"), ("00:07", "i changed jobs in May")]  # ASR
raw_aml = 0.35  # одно число от AML-движка

objects = [
    make_object("IdentityObject", "c-1042", {"name": raw_passport["name"], "dob": raw_passport["dob"]},
                "ocr-layout", "2.1", raw_passport["mrz_conf"]),
    make_object("TranscriptFeatures", "c-1042",
                {"segments": [{"t": t, "text": s} for t, s in raw_voice], "intent": "explain_income"},
                "asr-intent", "1.4", 0.88),
    make_object("RiskObject", "c-1042", {"aml_score": raw_aml}, "aml-engine", "7.0", 1.0),
]

# Плохой объект: парсер «забыл» provenance.
broken = make_object("IdentityObject", "c-2001", {"name": "Test"}, "ocr-layout", "2.1", 0.9)
del broken["provenance"]
objects.append(broken)

for o in objects:
    problems = check_contract(o)
    status = "принят" if not problems else "отклонён: " + ", ".join(problems)
    print(f'{o["object_type"]:<20} {o["entity_id"]}  {status}')
