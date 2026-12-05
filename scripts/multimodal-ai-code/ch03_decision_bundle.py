"""Глава 3: selective context retrieval. Собираем decision bundle:
structured state + semantic search + metadata filters + redaction + budget + hash.
Embedding здесь — «хэш слов»: без моделей и ключей API, но похожие тексты дают близкие векторы."""
import hashlib
import json
import math
import re

DIM = 32


def embed(text):
    vec = [0.0] * DIM
    for word in re.findall(r"[a-z]+", text.lower()):
        h = int(hashlib.md5(word.encode()).hexdigest(), 16)
        vec[h % DIM] += 1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def cosine(a, b):
    return sum(x * y for x, y in zip(a, b))


STATE = {"aml_score": 0.35, "biometric_confidence": 0.88, "income_mismatch": True}  # канонический источник

SEGMENTS = [  # (id, jurisdiction, policy, age_min, текст)
    ("s1", "EU", "kyc-3", 1, "customer says salary is four thousand per month"),
    ("s2", "EU", "kyc-3", 9, "customer changed jobs in may and salary changed"),
    ("s3", "EU", "kyc-3", 15, "customer asks about app fees and card colors"),
    ("s4", "US", "kyc-3", 2, "salary stated as six thousand for us tax form"),
    ("s5", "EU", "kyc-2", 3, "old policy note about salary and employer"),
    ("s6", "EU", "kyc-3", 4, "iban DE44500105175407324931 mentioned as salary account"),
]


def build_bundle(query, jurisdiction, policy, budget_words):
    q = embed(query)
    allowed = [s for s in SEGMENTS if s[1] == jurisdiction and s[2] == policy]  # фильтры метаданных
    ranked = sorted(
        ((cosine(q, embed(s[4])) * 0.8 + 0.2 / (1 + s[3]), s) for s in allowed),  # сходство + свежесть
        key=lambda x: (-x[0], x[1][0]),
    )
    evidence, used = [], 0
    for score, s in ranked:
        text = re.sub(r"\b[A-Z]{2}\d{20}\b", "[IBAN]", s[4])  # маскируем PII
        n = len(text.split())
        if used + n > budget_words:  # бюджет контекста
            continue
        used += n
        evidence.append({"id": s[0], "score": round(score, 3), "text": text})
    bundle = {"state": STATE, "evidence": evidence, "filters": [jurisdiction, policy], "budget": budget_words}
    canonical = json.dumps(bundle, sort_keys=True)
    bundle["hash"] = hashlib.sha256(canonical.encode()).hexdigest()[:12]
    return bundle


b1 = build_bundle("income mismatch salary", "EU", "kyc-3", 20)
for e in b1["evidence"]:
    print(e["id"], e["score"], e["text"])
print("слов в evidence:", sum(len(e["text"].split()) for e in b1["evidence"]), "из", b1["budget"])
print("hash:", b1["hash"])
print("тот же hash при повторной сборке:", b1["hash"] == build_bundle("income mismatch salary", "EU", "kyc-3", 20)["hash"])
